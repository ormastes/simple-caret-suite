#!/bin/sh
# Isolate the host and viewer in separate Xvfb instances. No action is
# attempted outside the private host display selected by xvfb-run.
set -eu
export screen='-screen 0 320x200x24 -nolisten tcp -noreset'
xvfb-run -a -s "$screen" sh -s -- "$1" "$2" "$3" "$(dirname "$0")" <<'HOST'
set -eu
remote=$1 d=$2
share= viewer= action= events=
cleanup() {
    for p in "$action" "$events" "$viewer" "$share"; do
        if [ -n "$p" ]; then kill "$p" 2>/dev/null || :; fi
    done
}
trap cleanup EXIT
token() {
    for i in $(seq 1 60); do
        if [ -s "$1" ]; then cat "$1"; return; fi
        sleep .05
    done
    exit 1
}
issue() {
    : > "$d/input"
    timeout -k 2 15 "$remote" grant-pointer "$DISPLAY" "$view" "$@" > "$d/input" &
    action=$!
    grant=$(token "$d/input")
    test "$grant" != "$view"
    test "${#grant}" -eq 12
}
point() {
    timeout 8 "$remote" --config "$d/client.conf" point fixture "$@"
}
refuse() {
    rc=0
    point "$@" || rc=$?
    test "$rc" -ne 0
    test "$rc" -ne 124
}
at() {
    xdotool getmouselocation --shell > "$d/location"
    grep -qx "X=$1" "$d/location"
    grep -qx "Y=$2" "$d/location"
}
stdbuf -oL xev -geometry 120x100+10+10 -event button > "$d/events" &
events=$!
timeout -k 2 45 "$remote" share "$DISPLAY" > "$d/share" &
share=$!
view=$(token "$d/share")
timeout -k 2 40 xvfb-run -a -s "$screen" "$remote" --config "$d/client.conf" view fixture "$view" &
viewer=$!
for i in $(seq 1 60); do
    if [ -d "$HOME/.caret-view.$view/used" ]; then break; fi
    sleep .05
done
if [ "$3" = --key-only ] || [ "$3" = --motion-only ]; then
    probe=key-smoke.py
    if [ "$3" = --motion-only ]; then probe=motion-smoke.py; fi
    python3 "$4/$probe" "$remote" "$d" "$view" &
    checker=$!
    for i in $(seq 1 400); do
        if [ -e "$d/drop-view" ]; then break; fi
        kill -0 "$checker"
        sleep .05
    done
    test -e "$d/drop-view"
    kill "$viewer"
    wait "$viewer" || :
    viewer=
    wait "$share" || :
    share=
    touch "$d/view-ended"
    wait "$checker"
    exit 0
fi
if [ "$3" = --drag-only ]; then
    # The start is chosen at the display. Invalid grants must not press.
    if "$remote" grant-pointer "$DISPLAY" "$view" drag 320 20; then exit 1; fi
    issue drag 33 44
    rc=0
    timeout 2 "$remote" grant-pointer "$DISPLAY" "$view" click > "$d/extra" || rc=$?
    test "$rc" -eq 3
    test ! -s "$d/extra"
    point "$grant" 88 71
    wait "$action"
    action=
    at 88 71
    grep -A3 ButtonPress "$d/events" | grep -Fq 'root:(33,44)'
    grep -A3 ButtonRelease "$d/events" | grep -Fq 'root:(88,71)'
    refuse "$grant" 50 60

    issue drag 50 60
    kill -TERM "-$action"
    wait "$action" || :
    action=
    refuse "$grant" 75 80
    test "$(grep -c ButtonPress "$d/events")" -eq 1

    # Widen the race deterministically *after* a real XTest press. End the
    # authenticated viewer before the host can move to the destination.
    export REAL_XDO=$(command -v xdotool) DRAG_FIXTURE=$d
    mkdir "$d/probe"
    cat > "$d/probe/xdotool" <<'WRAPPER'
#!/bin/sh
set -eu
if [ "$1" = mousedown ]; then
    "$REAL_XDO" "$@"
    echo pressed > "$DRAG_FIXTURE/pressed"
    for i in $(seq 1 60); do
        if [ -e "$DRAG_FIXTURE/disconnected" ]; then exit 0; fi
        sleep .05
    done
    exit 1
fi
exec "$REAL_XDO" "$@"
WRAPPER
    chmod 700 "$d/probe/xdotool"
    export PATH="$d/probe:$PATH"
    issue drag 45 55
    point "$grant" 91 75 &
    sender=$!
    test "$(token "$d/pressed")" = pressed
    kill "$viewer"
    wait "$viewer" || :
    viewer=
    wait "$share" || :
    share=
    touch "$d/disconnected"
    if wait "$sender"; then exit 1; fi
    if wait "$action"; then exit 1; fi
    action=
    at 45 55
    test "$(grep -c ButtonPress "$d/events")" -eq 2
    test "$(grep -c ButtonRelease "$d/events")" -eq 2
    echo 'PASS host-bound drag, revocation and local release after viewer loss'
    exit 0
fi
refuse "$view" 30 40
issue move
point "$grant" 30 40
wait "$action"
action=
at 30 40
refuse "$grant" 40 50
issue click
point "$grant" 45 55
wait "$action"
action=
at 45 55
grep -q ButtonPress "$d/events"
grep -q ButtonRelease "$d/events"
issue move
refuse "$grant" 320 10
wait "$action" && exit 1
action=
at 45 55
issue move
kill -TERM "-$action"
wait "$action" || :
action=
refuse "$grant" 90 80
at 45 55
issue move
kill "$viewer"
wait "$viewer" || :
viewer=
wait "$share" || :
share=
refuse "$grant" 101 85
wait "$action" && exit 1
action=
at 45 55
echo 'PASS one-use pointer grant, click release, bounds, revocation and viewer disconnect'
HOST
