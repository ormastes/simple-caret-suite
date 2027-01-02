"""Exercise the image prompt and the provider's stdin interface with a local CLI double."""
import hashlib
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


PROMPT = Path(__file__).resolve().parents[1] / "config/container/simple-dev/simple-dev-manual"
FAKE_CLI = r'''
import hashlib
import os
from pathlib import Path
import sys
import termios

args = sys.argv[1:]
session = Path(os.environ["CODEX_HOME"])
assert session.parent == Path(os.environ["TMPDIR"])
marker = session / "fixture-state"
if args == ["login", "--help"]:
    assert not list(session.iterdir())
    marker.write_text("fresh")
    if os.environ["CASE"] != "unsupported":
        print("      --with-api-key")
    if os.environ["CASE"] == "failed-help":
        sys.exit(4)
    stage = "help"
elif args == ["login", "--with-api-key"]:
    assert marker.read_text() == "fresh" and not sys.stdin.isatty()
    payload = sys.stdin.buffer.read()
    assert hashlib.sha256(payload).hexdigest() == os.environ["EXPECTED_DIGEST"]
    line = payload[:-1]
    assert line and line not in b"\x00".join(os.environb.values())
    assert line not in b"\x00".join(os.fsencode(arg) for arg in sys.argv)
    # An untrusted login diagnostic must not reach a transcript, even on failure.
    sys.stdout.buffer.write(payload)
    sys.stderr.buffer.write(payload)
    marker.write_text("ready")
    stage = "login"
elif not args:
    assert marker.read_text() == "ready" and sys.stdin.isatty()
    assert "manual_line" not in os.environ
    assert termios.tcgetattr(0)[3] & termios.ECHO
    stage = "tui"
else:
    sys.exit(12)
with Path(os.environ["STAGES"]).open("a") as stream:
    stream.write(stage + "\n")
if stage == "login" and os.environ["CASE"] == "declined":
    sys.exit(3)
'''


class ManualStdinTest(unittest.TestCase):
    def exercise(self, line, case, exit_code, stages):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            cli = root / "codex"
            cli.write_text("#!" + sys.executable + "\n" + FAKE_CLI)
            cli.chmod(0o755)
            temp = root / "temp"
            temp.mkdir()
            events = root / "events"
            events.touch()
            data = line + b"\n" if line is not None else b"\x04"
            env = dict(PATH=str(root) + ":/usr/bin:/bin", TMPDIR=str(temp), HOME=scratch,
                       CODEX_HOME=str(root / "unused-profile"), manual_line="exported-name-test",
                       EXPECTED_DIGEST=hashlib.sha256(data).hexdigest(), CASE=case, STAGES=str(events))
            master, slave = pty.openpty()
            transcript = bytearray()

            def wait_for(prompt):
                deadline = time.monotonic() + 3
                while prompt not in transcript:
                    left = deadline - time.monotonic()
                    self.assertGreater(left, 0, "prompt timed out")
                    self.assertTrue(select.select([master], [], [], left)[0], "missing prompt")
                    transcript.extend(os.read(master, 2048))
                self.assertFalse(termios.tcgetattr(slave)[3] & termios.ECHO)

            try:
                initial = termios.tcgetattr(slave)
                with subprocess.Popen(["sh", PROMPT], stdin=slave, stdout=slave,
                                      stderr=slave, cwd=root, env=env) as proc:
                    try:
                        wait_for(b"to open Codex: ")
                        os.write(master, b"API\n")
                        if case not in ("unsupported", "failed-help"):
                            wait_for(b"Manual API input (hidden): ")
                            os.write(master, data)
                        self.assertEqual(proc.wait(timeout=3), exit_code)
                        while select.select([master], [], [], 0)[0]:
                            transcript.extend(os.read(master, 2048))
                        self.assertEqual(termios.tcgetattr(slave), initial)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
            finally:
                os.close(master)
                os.close(slave)
            if line:
                self.assertFalse(line in transcript, "manual input leaked to terminal")
            self.assertEqual(events.read_text().splitlines(), stages)
            self.assertFalse(list(temp.iterdir()), "session home survived exit")
            self.assertFalse((root / "unused-profile").exists())

    def test_two_distinct_inputs_reach_login_then_tui(self):
        for line in (b'invented orchard & rain', br'-invented $HOME "arc"\trail'):
            self.exercise(line, "success", 0, ["help", "login", "tui"])

    def test_declined_login_is_quiet_and_stops_before_tui(self):
        self.exercise(b"invented refusal", "declined", 1, ["help", "login"])

    def test_unsupported_cli_stops_before_input(self):
        self.exercise(None, "unsupported", 2, ["help"])
        self.exercise(None, "failed-help", 2, [])

    def test_blank_and_eof_stop_before_login(self):
        for line in (b"", None):
            self.exercise(line, "empty", 2, ["help"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
