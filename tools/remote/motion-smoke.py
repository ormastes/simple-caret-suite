"""Only called from the two-display Xvfb fixture in pointer-smoke.sh."""
import contextlib
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

remote, temp, view = sys.argv[1:]
client = [remote, "--config", temp + "/client.conf", "motion", "fixture"]
offer = [remote, "grant-motion", os.environ["DISPLAY"], view]
signal.alarm(30)


def location():
    result = subprocess.check_output(["xdotool", "getmouselocation", "--shell"], text=True)
    values = dict(line.split("=") for line in result.splitlines())
    return (int(values["X"]), int(values["Y"]))


def deny(token):
    code = subprocess.run(client + [token], input=b"2 3\n", timeout=4).returncode
    assert code != 0


@contextlib.contextmanager
def session(count):
    host = subprocess.Popen(offer + [str(count)], text=True, start_new_session=True,
                            stdout=subprocess.PIPE)
    try:
        grant = host.stdout.readline().strip()
        assert len(grant) == 12
        with subprocess.Popen(client + [grant], text=True, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, bufsize=1) as user:
            assert user.stdout.readline() == f"ready {count}\n"
            yield host, user, grant
            if not user.stdin.closed:
                user.stdin.close()
    finally:
        if host.poll() is None:
            os.killpg(host.pid, signal.SIGTERM)
        host.wait(timeout=4)


def move(user, index, x, y):
    user.stdin.write(f"{x} {y}\n")
    assert user.stdout.readline() == f"moved {index}\n"
    assert location() == (x, y)


for invalid in ("0", "61", "-1"):
    assert subprocess.run(offer + [invalid]).returncode == 2
deny(view)
with session(3) as (host, user, token):
    deny(token)
    move(user, 1, 40, 35)
    start = time.monotonic()
    move(user, 2, 60, 40)
    move(user, 3, 80, 55)
    assert time.monotonic() - start >= .17
    assert host.wait(timeout=3) == 0 and user.wait(timeout=3) == 0
deny(token)
with session(8) as (host, user, token):
    user.stdin.write("320 200\n")
    assert user.wait(timeout=3) != 0 and host.wait(timeout=3) != 0
    assert location() == (80, 55)
with session(6) as (host, user, token):
    move(user, 1, 35, 30)
    user.stdin.close()
    assert user.wait(timeout=3) == 0 and host.wait(timeout=3) == 0
deny(token)
with session(5) as (host, user, token):
    move(user, 1, 50, 55)
    os.killpg(host.pid, signal.SIGTERM)
    assert host.wait(timeout=3) != 0
    user.stdin.write("12 34\n")
    assert user.wait(timeout=3) != 0
    assert location() == (50, 55)
with session(5) as (host, user, token):
    before = location()
    user.stdin.write("00000001 0000023\n")
    assert user.wait(timeout=3) != 0 and host.wait(timeout=3) != 0
    assert location() == before
with session(4) as (host, user, token):
    assert user.wait(timeout=7) != 0
    assert host.wait(timeout=3) == 0
with session(4) as (host, user, token):
    move(user, 1, 65, 45)
    (Path(temp) / "drop-view").touch()
    for _ in range(60):
        if (Path(temp) / "view-ended").exists():
            break
        time.sleep(.05)
    assert (Path(temp) / "view-ended").exists()
    user.stdin.write("98 73\n")
    assert user.wait(timeout=3) != 0 and host.wait(timeout=3) != 0
    assert location() == (65, 45)
assert "ButtonPress" not in (Path(temp) / "events").read_text()
print("PASS bounded motion, rate, isolation, replay, revocation, idle and disconnects")
