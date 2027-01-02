"""Exercise one arrow on a test-owned window, never the current focus."""
import os
from pathlib import Path
import pty
import re
import select
import signal
import subprocess
import sys
import time

remote, directory, view = sys.argv[1:]
root = Path(directory)
ssh = [remote, "--config", str(root / "client.conf"), "key", "fixture"]
log = root / "arrows"
signal.alarm(24)


def read_until(fd, expression):
    text = b""
    while select.select([fd], [], [], 4)[0]:
        try:
            chunk = os.read(fd, 4096)
        except OSError:
            break
        if not chunk:
            break
        text += chunk
        found = re.search(expression, text)
        if found:
            return found[1].decode()
    raise AssertionError(text[-200:])


def request(window, case):
    pid, fd = pty.fork()
    if pid == 0:
        os.execv(remote, [remote, "grant-key", os.environ["DISPLAY"], view, window, "Right"])
    try:
        token = read_until(fd, rb"([a-zA-Z0-9]{12})\r?\n")
        with subprocess.Popen(ssh + [token]) as client:
            prompt = read_until(fd, rb"by typing (Right [0-9a-f]{8})")
            if case == "stale":
                subprocess.run(["xprop", "-id", window, "-remove", "_CARET_NAV_TARGET"], check=True)
            if case == "disconnect":
                (root / "drop-view").touch()
                for _ in range(60):
                    if (root / "view-ended").exists():
                        break
                    time.sleep(.05)
                assert (root / "view-ended").exists()
            if case == "cancel":
                prompt = "no"
            os.write(fd, (prompt + "\n").encode())
            code = client.wait(timeout=5)
            _, raw = os.waitpid(pid, 0)
            assert (code == 0) == (case == "approve"), code
            assert (os.waitstatus_to_exitcode(raw) == 0) == (case == "approve")
        assert subprocess.run(ssh + [token], timeout=4).returncode != 0
    finally:
        os.close(fd)


with log.open("wb") as output:
    tester = subprocess.Popen(["stdbuf", "-oL", "xev", "-name", "CaretKeyFixture", "-event", "keyboard"], stdout=output)
    try:
        target = subprocess.check_output(
            ["xdotool", "search", "--sync", "--name", "^CaretKeyFixture$"],
            text=True, timeout=4).splitlines()[0]
        request(target, "cancel")
        request(target, "stale")
        assert "KeyPress event" not in log.read_text()
        request(target, "approve")
        events = log.read_text()
        for event in ("KeyPress", "KeyRelease"):
            assert events.count(event + " event") == 1, events[-900:]
            assert re.search(event + r" event, .*synthetic YES, window " + hex(int(target)), events)
        assert events.count("Right)") == 2
        request(target, "disconnect")
        assert log.read_text().count("KeyPress event") == 1
        print("PASS directed arrow, release, cancellation, stale window, replay and disconnect")
    finally:
        tester.terminate()
        tester.wait(timeout=3)
