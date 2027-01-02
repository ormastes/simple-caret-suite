#!/bin/sh
# Isolate the host and viewer in separate Xvfb instances. No action is
# attempted outside the private host display selected by xvfb-run.
set -eu
export screen='-screen 0 320x200x24 -nolisten tcp -noreset'
xvfb-run -a -s "$screen" sh -s -- "$1" "$2" <<'HOST'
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
    timeout -k 2 15 "$remote" grant-pointer "$DISPLAY" "$view" "$1" > "$d/input" &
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
