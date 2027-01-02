"""Hosted Linux loopback fixture. Only control the isolated test tmux socket."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import pty
import select
import signal
import struct
import subprocess
import sys
import termios
import time


remote, temp = sys.argv[1:]
root = Path(temp)
socket = root / f"tmux-{os.getuid()}" / "caret-remote"
base = [remote, "--config", str(root / "client.conf")]
os.environ["TERM"] = "xterm-256color"


def resize(fd, rows, cols):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))


@contextmanager
def terminal(mode, name):
    pid, fd = pty.fork()
    if pid == 0:
        resize(0, 24, 80)
        os.execv(remote, base + [mode, "fixture", name])
    try:
        yield fd, pid
    finally:
        os.close(fd)
        try:
            if not os.waitpid(pid, os.WNOHANG)[0]:
                os.killpg(pid, signal.SIGTERM)
                os.waitpid(pid, 0)
        except ChildProcessError:
            pass


def receive(fd, required):
    output = b""
    deadline = time.monotonic() + 6
    while time.monotonic() < deadline:
        if select.select([fd], [], [], .25)[0]:
            try:
                data = os.read(fd, 8192)
            except OSError:
                break
            if not data:
                break
            output += data
            if required in output:
                return
    raise AssertionError((required, output[-500:]))


def status(pid, expected):
    deadline = time.monotonic() + 4
    while time.monotonic() < deadline:
        done, code = os.waitpid(pid, os.WNOHANG)
        if done:
            assert os.waitstatus_to_exitcode(code) == expected, code
            return
        time.sleep(.05)
    raise AssertionError("terminal did not exit")


def sessions():
    return subprocess.check_output(base + ["workspaces", "fixture"], timeout=5)


try:
    # Refuse to create a session if login startup changed the test socket root.
    location = subprocess.check_output(base + ["exec", "fixture", "/usr/bin/printenv", "TMUX_TMPDIR"], timeout=5)
    assert location.strip() == os.fsencode(root)
    with terminal("workspace", "ct01-main") as (fd, pid):
        receive(fd, b"ct01-main")
        assert socket.is_socket()
        os.write(fd, b" CT01_PROOF=retained; echo ready_$CT01_PROOF\r")
        receive(fd, b"ready_retained")
        resize(fd, 34, 112)
        # A complete status redraw follows a window resize.
        receive(fd, b"ct01-main")
        os.write(fd, b" stty size\r")
        receive(fd, b"33 112")
        # OpenSSH's local disconnect escape simulates interruption without
        # killing the shell process inside the persistent host session.
        os.write(fd, b"\r~.")
        receive(fd, b"Disconnected from fixture")
        status(pid, 255)
    assert b"ct01-main:" in sessions()
    with terminal("reconnect", "ct01") as (fd, pid):
        status(pid, 1)
    with terminal("reconnect", "ct01-main") as (fd, pid):
        receive(fd, b"ct01-main")
        os.write(fd, b" echo resumed_$CT01_PROOF\r")
        receive(fd, b"resumed_retained")
        os.write(fd, b"\x02d")
        status(pid, 0)
    (root / "known").write_text((root / "known").read_text().split()[0]
                                 + " " + (root / "other.pub").read_text())
    with terminal("reconnect", "ct01-main") as (fd, pid):
        receive(fd, b"HOST IDENTIFICATION HAS CHANGED")
        status(pid, 255)
    print("PASS terminal resize, loss, exact reconnect, retained shell, detach and changed key")
finally:
    if socket.is_socket():
        subprocess.run(["/usr/bin/tmux", "-S", str(socket), "kill-server"], timeout=3)
