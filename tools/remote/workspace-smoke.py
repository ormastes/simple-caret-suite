"""Hosted Linux loopback fixture. Only control the isolated test tmux socket."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import shlex
import signal
import struct
import subprocess
import sys
import termios
import time


remote, temp = sys.argv[1:3]
root = Path(temp)
socket = root / f"tmux-{os.getuid()}" / "caret-remote"
base = [remote, "--config", str(root / "client.conf")]
os.environ["TERM"] = "xterm-256color"


def resize(fd, rows, cols):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))


@contextmanager
def terminal(mode, name, *args):
    pid, fd = pty.fork()
    if pid == 0:
        resize(0, 24, 80)
        os.execv(remote, base + [mode, "fixture", name, *args])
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
                return output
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


def mux(*args):
    return subprocess.check_output(
        ["/usr/bin/tmux", "-S", str(socket), "-f", "/dev/null", *args],
        text=True, timeout=4).strip()


def picker():
    socket.parent.mkdir(mode=0o700, exist_ok=True)
    mux("new-session", "-d", "-s", "ct01-main")
    mux("select-pane", "-T", "hidden-test-title")
    for i in range(9):
        mux("new-window", "-d", "-t", "=ct01-main:", "sleep 60")
    prompt = b"q quit"
    with terminal("pick", "ct01-main") as (fd, pid):
        page = receive(fd, prompt)
        assert b"1-9 of 10" in page and b"[current]" in page
        assert b"hidden-test-title" not in page
        os.write(fd, b"n\r")
        assert b"10-10 of 10" in receive(fd, prompt)
        os.write(fd, b"p\r")
        assert b"1-9 of 10" in receive(fd, prompt)
        mux("new-window", "-d", "-t", "=ct01-main:", "sleep 60")
        os.write(fd, b"r\r")
        assert b"1-9 of 11" in receive(fd, prompt)
        os.write(fd, b"q\r")
        status(pid, 0)
    with terminal("pick", "ct01-main") as (fd, pid):
        receive(fd, prompt)
        os.write(fd, b"n\r")
        receive(fd, prompt)
        mux("kill-window", "-t", "=ct01-main:10")
        mux("new-window", "-d", "-t", "=ct01-main:10", "sleep 60")
        os.write(fd, b"2\r")
        receive(fd, b"Selection is stale")
        status(pid, 3)
    with terminal("pick", "ct01-main") as (fd, pid):
        receive(fd, prompt)
        os.write(fd, b"n\r")
        receive(fd, prompt)
        os.write(fd, b"1\r")
        receive(fd, b"ct01-main")
        assert mux("display-message", "-p", "-t", "=ct01-main:", "#{window_index}") == "9"
        os.write(fd, b"\x02d")
        status(pid, 0)
    picker_handoff()
    print("PASS picker paging, refresh, metadata privacy, quit, replacement rejection and PTY selection")


def picker_handoff():
    # The attached fixture accepts text into an isolated file. Any pasted
    # line after the menu number must be discarded before interactive SSH.
    sink = root / "pane-input"
    mux("new-session", "-d", "-s", "pick-test", "cat > " + shlex.quote(str(sink)))
    with terminal("pick", "pick-test") as (fd, pid):
        receive(fd, b"q quit")
        os.write(fd, b"1\rstale-menu-line\r")
        receive(fd, b"pick-test")
        os.write(fd, b"attached-line\r")
        for _ in range(60):
            if sink.exists() and b"attached-line" in sink.read_bytes():
                break
            time.sleep(.05)
        assert sink.read_text() == "attached-line\n"
        os.write(fd, b"\x02d")
        status(pid, 0)


def panes():

    def command(mode, name, *args, code=0):
        result = subprocess.run(base + [mode, "fixture", name, *args], text=True,
                                capture_output=True, timeout=6)
        assert result.returncode == code, result
        return result.stdout.strip()

    def reference(row):
        assert re.fullmatch(r"\d+(?:\.\d+){4} window=\d+ pane=\d+ active_window=[01] "
                            r"active_pane=[01] size=\d+x\d+", row), row
        return row.split()[0]

    socket.parent.mkdir(mode=0o700, exist_ok=True)
    mux("new-session", "-d", "-s", "ct01-main")
    mux("select-pane", "-T", "private-title")
    mux("new-session", "-d", "-s", "other")
    other = reference(command("panes", "other"))
    first = reference(command("panes", "ct01-main"))
    assert other != first
    command("split", "ct01-main", "bad", code=2)
    command("panes", "ct01", code=1)
    second = reference(command("split", "ct01-main", "right"))
    rows = command("panes", "ct01-main").splitlines()
    assert [reference(row) for row in rows] == [first, second]
    assert "active_pane=1" in rows[0] and "active_pane=0" in rows[1]
    with terminal("pane", "ct01-main", other) as (_, pid):
        status(pid, 3)
    with terminal("pane", "ct01-main", second) as (fd, pid):
        receive(fd, b"ct01-main")
        assert mux("display-message", "-p", "-t", "=ct01-main:", "#{pane_id}") == "%" + second.split(".")[-1]
        os.write(fd, b"\x02d")
        status(pid, 0)
    mux("kill-pane", "-t", "%" + second.split(".")[-1])
    replacement = reference(command("split", "ct01-main", "below"))
    assert replacement != second
    with terminal("pane", "ct01-main", second) as (_, pid):
        status(pid, 3)
    print("PASS private pane listing, two split directions, exact attach, stale and foreign rejection")


try:
    # Refuse to create a session if login startup changed the test socket root.
    location = subprocess.check_output(base + ["exec", "fixture", "/usr/bin/printenv", "TMUX_TMPDIR"], timeout=5)
    assert location.strip() == os.fsencode(root)
    if sys.argv[3:] == ["--picker-only"]:
        picker()
        sys.exit(0)
    if sys.argv[3:] == ["--panes-only"]:
        panes()
        sys.exit(0)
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
