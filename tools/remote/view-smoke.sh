#!/bin/sh
# Called by smoke.sh inside its disposable SSH fixture. Only capture two
# fresh, cookie-protected Xvfb displays. Never sample the caller's desktop.
set -eu
export screen='-screen 0 320x200x24 -nolisten tcp -noreset'
xvfb-run -a -s "$screen" sh -s -- "$1" "$2" <<'HOST'
set -eu
export remote=$1 d=$2 source_display=$DISPLAY source_auth=$XAUTHORITY
rc=0
"$remote" share not-a-display > /dev/null || rc=$?
test "$rc" -eq 2
rc=0
"$remote" --config "$d/client.conf" view fixture abcd.invalid > /dev/null || rc=$?
test "$rc" -eq 2
xsetroot -solid '#ee2020'
timeout -k 2 20 "$remote" share "$DISPLAY" > "$d/grant" &
share=$!
export share
trap 'kill "$share" 2>/dev/null || :' EXIT
for i in $(seq 1 50); do
    if [ -s "$d/grant" ]; then break; fi
    sleep .05
done
grant=$(cat "$d/grant")
test "${#grant}" -eq 12
export grant
xvfb-run -a -s "$screen" sh -s <<'VIEW'
set -eu
test "$source_display" != "$DISPLAY"
timeout -k 2 15 "$remote" --config "$d/client.conf" view fixture "$grant" &
viewer=$!
trap 'kill "$viewer" 2>/dev/null || :' EXIT
wait_color() {
    for i in $(seq 1 25); do
        kill -0 "$viewer"
        timeout 2 gst-launch-1.0 -q ximagesrc num-buffers=1 show-pointer=false ! \
            videoconvert ! video/x-raw,format=RGB ! filesink location="$d/frame"
        # RGB, 320 pixels wide, middle of row 100.
        set -- "$1" $(od -An -tu1 -j 96480 -N3 "$d/frame")
        if [ "$1" = red ] && [ "$2" -gt 190 ] && [ "$4" -lt 75 ]; then return; fi
        if [ "$1" = blue ] && [ "$4" -gt 190 ] && [ "$2" -lt 75 ]; then return; fi
        sleep .1
    done
    echo "Timed out waiting for $1, RGB was $2 $3 $4" >&2
    exit 1
}
wait_color red
DISPLAY=$source_display XAUTHORITY=$source_auth xsetroot -solid '#2020ee'
wait_color blue
rc=0
timeout 5 "$remote" --config "$d/client.conf" view fixture "$grant" >/dev/null 2>&1 || rc=$?
test "$rc" -ne 0
test "$rc" -ne 124
# Signal the host terminal group and require prompt EOF at the viewer.
kill -TERM "-$share"
for i in $(seq 1 30); do
    if ! kill -0 "$viewer" 2>/dev/null; then break; fi
    sleep .1
done
if kill -0 "$viewer" 2>/dev/null; then exit 1; fi
VIEW
wait "$share" || :
test ! -e "$HOME/.caret-view.$grant"
echo 'PASS private Xvfb red then blue over SSH, single viewer, grant removed'
HOST
