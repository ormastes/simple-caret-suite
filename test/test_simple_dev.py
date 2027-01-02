"""Offline tests. All child executables and artifacts stay disposable."""
import os
from pathlib import Path
import pty
import select
import subprocess
import sys
import tempfile
import termios
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
ITEM2 = os.environ.get("ITEM2_DRIVER")
PLAN = ROOT / "scripts/simple-dev-plan.py"
BUILD = ROOT / "scripts/build-simple-dev.shs"
LINUX = ROOT / "config/container/simple-dev"
WINDOWS = ROOT / "config/container/simple-dev-windows"
IMAGE = "sha256:" + "a" * 64
ENV = {"PATH": "/usr/bin:/bin"}


def run(argv, data="", env=None):
    return subprocess.run(argv, input=data, text=True, capture_output=True,
                          env=env or ENV, timeout=4)


def plan(host, arch, receipt, worker="worker-b"):
    return run([sys.executable, "-B", PLAN, "--host", host, "--worker", worker,
                "--worker-arch", arch, "--controller", "controller-a", "--uid", "test-job",
                "--snapshot", "b" * 64, "--revision", "fixture"], receipt)


class SimpleDevTest(unittest.TestCase):
    @unittest.skipUnless(ITEM2, "set ITEM2_DRIVER to test the platform-image driver integration")
    def test_item2_receipt_to_explicit_worker(self):
        for host, row, cpu, worker_arch in [
            ("linux", "linux-arm64", "arm64", "aarch64"),
            ("linux", "linux-amd64", "amd64", "x86_64"),
            ("windows", "linux-amd64", "amd64", "x86_64"),
            ("mac", "mac-arm64", "arm64", "arm64"),
            ("mac", "mac-amd64", "amd64", "x86_64"),
        ]:
            with self.subTest(host=host, row=row):
                verified = run(["sh", ITEM2, "verify", row, "linux/" + cpu, IMAGE])
                self.assertEqual(verified.returncode, 0, verified.stderr)
                planned = plan(host, worker_arch, verified.stdout)
                self.assertEqual(planned.returncode, 0, planned.stderr)
                for field in ('autoPlace: false', 'workerId: "worker-b"', 'provider: "codex-manual"',
                              'profileRef: ""', 'imageArch: "' + worker_arch + '"',
                              'imageRef: "' + IMAGE + '"', 'imageDigest: "' + IMAGE[7:] + '"'):
                    self.assertIn(field, planned.stdout)

    def test_invalid_plans_produce_no_sdn(self):
        ok = f"row=linux-arm64 platform=linux/arm64 config_id={IMAGE}\n"
        for rcpt, cpu, worker in [
            (ok, "arm64", "local"), (ok, "arm64", "controller-a"),
            (ok, "x86_64", "worker-b"), (ok + ok, "arm64", "worker-b"),
            (ok[:-2], "arm64", "worker-b"), (ok.replace("row=linux-arm64", "row=mac-arm64"), "arm64", "worker-b"),
            (f"row=windows-amd64 platform=windows/amd64 config_id={IMAGE}", "x86_64", "worker-b"),
        ]:
            with self.subTest(cpu=cpu, worker=worker, receipt=rcpt):
                result = plan("windows", cpu, rcpt, worker)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    @unittest.skipUnless(ITEM2, "set ITEM2_DRIVER to test the platform-image driver integration")
    def test_item2_build_entry_with_recording_engine(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            context = base / "dev image"
            (context / "sdk/bin").mkdir(parents=True)
            for src in ("simple-dev-manual", ".dockerignore"):
                (context / src).write_bytes((LINUX / src).read_bytes())
            for name in ("codex", "sdk/bin/simple"):
                (context / name).write_text("#!/bin/sh\nexit 0\n")
                (context / name).chmod(0o755)
            (context / "simple-dev-manual").chmod(0o755)
            # This private PATH command records argv and returns simulated metadata.
            # No real image engine, socket or image is used.
            docker = base / "docker"
            docker.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >> "$TRACE"\n'
                              'case " $* " in *" build "*) echo "$ID";; '
                              '*" image inspect "*) echo "linux/amd64 $ID";; *) exit 3;; esac\n')
            docker.chmod(0o755)
            trace = base / "args"
            env = dict(ENV, PATH=str(base) + ":" + ENV["PATH"], TRACE=str(trace), ID=IMAGE,
                       HOME=str(base), TMPDIR=str(base))
            args = ["sh", BUILD, ITEM2, "linux-amd64", "docker", "localhost/dev:fixture", context]
            result = run(args, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(str(LINUX / "Containerfile"), trace.read_text().splitlines())
            self.assertIn(str(context.resolve()), trace.read_text().splitlines())
            self.assertEqual(plan("linux", "x86_64", result.stdout).returncode, 0)
            before = trace.read_bytes()
            (context / "simple-dev-manual").write_text("mismatch")
            self.assertNotEqual(run(args, env=env).returncode, 0)
            self.assertEqual(before, trace.read_bytes())

    def test_windows_build_recipe_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            ctx = Path(temp)
            (ctx / "sdk/bin").mkdir(parents=True)
            for exe in ("sdk/bin/simple.exe", "codex.exe"):
                (ctx / exe).touch()
                (ctx / exe).chmod(0o755)
            for src in ("simple-dev-manual.ps1", ".dockerignore"):
                (ctx / src).write_bytes((WINDOWS / src).read_bytes())
            driver = ctx / "driver"
            driver.write_text('printf "%s\\n" "$@"\n')
            result = run(["sh", BUILD, driver, "windows-amd64", "docker", "local/test:1", ctx])
            self.assertEqual(result.stdout.splitlines(),
                             ["build", "windows-amd64", "docker", "local/test:1", str(WINDOWS / "Containerfile"), str(ctx)])

    def test_prompt_refuses_pipe(self):
        result = run(["sh", LINUX / "simple-dev-manual"], "DEMO-ONLY\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("DEMO-ONLY", result.stderr + result.stdout)

    def terminal_case(self, data, expected):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "codex"
            fake.write_text('#!/bin/sh\n[ "$SIMPLE_FIXTURE_API_KEY" = DEMO-ONLY ] || exit 9\n'
                            'case "$*" in *DEMO-ONLY*) exit 8;; esac\n'
                            'printf "fake-cli-ready\\n"\n')
            fake.chmod(0o755)
            master, slave = pty.openpty()
            try:
                initial = termios.tcgetattr(slave)
                with subprocess.Popen(["sh", LINUX / "simple-dev-manual"],
                                      stdin=slave, stdout=slave, stderr=slave,
                                      env=dict(ENV, HOME=tmp, PATH=tmp + ":" + ENV["PATH"])) as proc:
                    try:
                        output = b""
                        deadline = time.monotonic() + 3
                        while not output.endswith(b"Codex: "):
                            seconds = deadline - time.monotonic()
                            self.assertGreater(seconds, 0)
                            self.assertTrue(select.select([master], [], [], seconds)[0])
                            output += os.read(master, 1024)
                        self.assertFalse(termios.tcgetattr(slave)[3] & termios.ECHO)
                        os.write(master, data)
                        self.assertEqual(proc.wait(timeout=2), expected)
                        while select.select([master], [], [], 0)[0]:
                            output += os.read(master, 1024)
                        self.assertEqual(b"fake-cli-ready" in output, expected == 0)
                        self.assertEqual(output.count(b"DEMO-ONLY"), 1)  # only in the prompt
                        self.assertNotIn(b"NOT-THE-FIXTURE", output)
                        self.assertEqual(termios.tcgetattr(slave), initial)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
            finally:
                os.close(slave)
                os.close(master)

    def test_pty_manual_input(self):
        self.terminal_case(b"DEMO-ONLY\n", 0)

    def test_pty_rejected_and_eof(self):
        self.terminal_case(b"NOT-THE-FIXTURE\n", 2)
        self.terminal_case(b"\x04", 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
