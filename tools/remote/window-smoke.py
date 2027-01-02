"""Private Xvfb host and viewer only. Never capture the caller's display."""
import ctypes
import os
from pathlib import Path
import signal
import subprocess as sp
import sys
import time

remote, temp = sys.argv[1:3]
root = Path(temp)
display = os.environ["DISPLAY"]
signal.alarm(35)


def view(token):
    assert display != os.environ["SOURCE_DISPLAY"]
    args = [remote, "--config", temp + "/client.conf", "view", "fixture", token]
    with sp.Popen(args) as viewer:
        try:
            for _ in range(40):
                assert viewer.poll() is None
                image = sp.check_output([
                    "gst-launch-1.0", "-q", "ximagesrc", "num-buffers=1",
                    "show-pointer=false", "!", "videoconvert", "!",
                    "video/x-raw,format=RGB", "!", "fdsink", "fd=1"], timeout=3)
                assert len(image) == 320 * 200 * 3
                def pixel(x):
                    start = (50 * 320 + x) * 3
                    return image[start:start + 3]
                if pixel(30)[0] > 180 and pixel(30)[1] < 60:
                    assert max(pixel(150)) < 50, pixel(150)
                    assert max(pixel(250)) < 50, pixel(250)
                    layout = sp.check_output(["xwininfo", "-root", "-tree"])
                    assert b"200x120" in layout, layout[-300:]
                    (root / "seen").touch()
                    break
                time.sleep(.1)
            else:
                raise AssertionError("no red window at the viewer")
            viewer.wait(timeout=7)
        finally:
            if viewer.poll() is None:
                viewer.terminate()


if len(sys.argv) == 4:
    view(sys.argv[3])
    sys.exit(0)


# Allocate everything shown on the host here. Xvfb is started by smoke.sh.
x = ctypes.CDLL("libX11.so.6")
x.XOpenDisplay.restype = ctypes.c_void_p
conn = ctypes.c_void_p(x.XOpenDisplay(None))
assert conn.value
assert x.XScreenCount(conn) == 2
desktop = x.XDefaultRootWindow(conn)
sp.run(["xsetroot", "-solid", "#00ff00"], check=True)


def paint(left, color):
    window = x.XCreateSimpleWindow(conn, desktop, left, 20, 200, 120, 0, 0, color)
    x.XMapWindow(conn, window)
    x.XSync(conn, False)
    return window


def reject(*args):
    result = sp.run([remote, *args], stdout=sp.PIPE, timeout=3)
    assert result.returncode != 0 and len(result.stdout.strip()) != 12


other_screen = x.XRootWindow(conn, 1)
reject("share-window", display, str(other_screen))
selected = paint(20, 0xff0000)
# A reader connecting after the identity marker is lost gets zero bytes.
# Use the same pinned SSH fixture to inspect the FIFO before decoding.
with sp.Popen([remote, "share-window", display, str(selected)], stdout=sp.PIPE, text=True) as pending:
    try:
        stale = pending.stdout.readline().strip()
        assert len(stale) == 12
        sp.run(["xprop", "-id", str(selected), "-remove", "_CARET_SHARE_TARGET"], check=True)
        stream = Path.home() / (".caret-view." + stale) / "frames"
        data = sp.check_output([remote, "--config", temp + "/client.conf", "exec",
                                "fixture", "cat", str(stream)], timeout=4)
        assert data == b"" and pending.wait(timeout=4) != 0
    finally:
        if pending.poll() is None:
            pending.terminate()

overlay = paint(120, 0x0000ff)
reject("share-window", display, str(desktop))
reject("share-window", display, "")
reject("share-window", display, "0")
with sp.Popen([remote, "share-window", display, str(selected)], stdout=sp.PIPE, text=True) as host:
    try:
        token = host.stdout.readline().strip()
        assert len(token) == 12
        os.environ["SOURCE_DISPLAY"] = display
        viewer = sp.Popen(["xvfb-run", "-a", "-s", "-screen 0 320x200x24 -nolisten tcp -noreset",
                           sys.executable, __file__, remote, temp, token])
        try:
            for _ in range(80):
                assert viewer.poll() is None
                if (root / "seen").exists():
                    break
                time.sleep(.1)
            assert (root / "seen").exists()
            reject("grant-pointer", display, token, "click")
            reject("grant-motion", display, token, "10")
            x.XDestroyWindow(conn, selected)
            x.XSync(conn, False)
            host.wait(timeout=5)
            assert viewer.wait(timeout=5) == 0
        finally:
            if viewer.poll() is None:
                viewer.terminate()
    finally:
        if host.poll() is None:
            host.terminate()
assert not (Path.home() / (".caret-view." + token)).exists()
print("PASS selected window dimensions, overlay excluded, input refused and teardown")
