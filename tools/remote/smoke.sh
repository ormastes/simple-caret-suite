#!/bin/sh
# Disposable unprivileged loopback fixture, no changes to account SSH settings.
set -eu
remote=$(realpath "$1")
scope=${2:-all}
case "$scope" in
    all) ;;
    --view-only|--window-only|--workspace-only|--panes-only|--picker-only|--pointer-only|--drag-only|--key-only|--motion-only) ;;
    --shs-only) : "${SHS_BIN:?Pass an absolute path to the hosted SHS executable}" ;;
    *) echo "Usage: $0 REMOTE [--shs-only|--view-only|--window-only|--workspace-only|--panes-only|--picker-only|--pointer-only|--drag-only|--key-only|--motion-only]" >&2; exit 2 ;;
esac
d=$(mktemp -d "$HOME/.caret-ssh.XXXXXX")
server=
cleanup() {
    if [ -n "$server" ]; then kill "$server" 2>/dev/null || true; fi
    rm -r "$d"
}
trap cleanup EXIT
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')
for key in host client other; do
    ssh-keygen -q -t ed25519 -N '' -f "$d/$key"
done
cat > "$d/server" <<SERVER
ListenAddress 127.0.0.1
Port $port
PidFile $d/pid
HostKey $d/host
AuthorizedKeysFile $d/client.pub
PasswordAuthentication no
KbdInteractiveAuthentication no
AllowUsers $(id -un)
DisableForwarding yes
SetEnv PATH=$d:/usr/bin:/bin TMUX_TMPDIR=$d
SERVER
cat > "$d/client.conf" <<CLIENT
Host fixture
    HostName 127.0.0.1
    Port $port
    UserKnownHostsFile $d/known
    GlobalKnownHostsFile /dev/null
    IdentitiesOnly yes
    IdentityFile $d/client
CLIENT
pin() {
    printf '[127.0.0.1]:%s ' "$port" > "$d/known"
    cat "$d/$1.pub" >> "$d/known"
}
run() {
    timeout 10 "$remote" --config "$d/client.conf" "$@"
}
expect_code() {
    expected=$1
    shift
    code=0
    run "$@" > "$d/out" 2> "$d/err" || code=$?
    if [ "$code" != "$expected" ]; then
        cat "$d/out" "$d/err"
        echo "expected $expected got $code"
        exit 1
    fi
}
pin host
/usr/sbin/sshd -D -e -f "$d/server" &
server=$!
python3 - "$port" <<'PY'
import socket, sys, time
for i in range(50):
    try:
        socket.create_connection(("127.0.0.1",int(sys.argv[1])),timeout=.1).close()
        break
    except OSError:
        time.sleep(.05)
else:
    sys.exit("sshd did not start")
PY
if [ "$scope" = --pointer-only ] || [ "$scope" = --drag-only ] || [ "$scope" = --key-only ] || [ "$scope" = --motion-only ]; then
    sh "$(dirname "$0")/pointer-smoke.sh" "$remote" "$d" "$scope"
    exit 0
fi
if [ "$scope" = --workspace-only ] || [ "$scope" = --panes-only ] || [ "$scope" = --picker-only ]; then
    python3 "$(dirname "$0")/workspace-smoke.py" "$remote" "$d" "$scope"
    exit 0
fi
if [ "$scope" = --window-only ]; then
    xvfb-run -a -s "-screen 0 320x200x24 -screen 1 160x120x24 -nolisten tcp -noreset" python3 "$(dirname "$0")/window-smoke.py" "$remote" "$d"
    exit 0
fi
if [ "$scope" = --view-only ]; then
    sh "$(dirname "$0")/view-smoke.sh" "$remote" "$d"
    exit 0
fi
if [ -n "${SHS_BIN:-}" ]; then
    ln -s "$(realpath "$SHS_BIN")" "$d/shs"
    # Verify the provider inside the actual SSH session. A host shell
    # capable of interpreting echo alone cannot establish SHS coverage.
    expect_code 0 exec fixture shs --version
    grep -E '^shs [0-9.]+ [(]SimpleOS Hosted Shell[)]$' "$d/out"
    printf 'echo caret-runtime-check\nexpr 19 + 23\n' > "$d/live.shs"
    expect_code 0 run fixture "$d/live.shs"
    printf 'caret-runtime-check\n42\n' > "$d/live.expected"
    cmp "$d/live.expected" "$d/out"
    printf 'exit 31\n' > "$d/status.shs"
    expect_code 31 run fixture "$d/status.shs"
    unlink "$d/shs"
    echo 'PASS hosted SHS over SSH'
    if [ "$scope" = --shs-only ]; then exit 0; fi
fi
# A recording provider checks the transport contract independently of SHS.
script="$d/sample '한글'.shs"
printf 'echo caller-selected-script\n' > "$script"
expect_code 2 run fixture "$d"
expect_code 2 run fixture -
cat > "$d/shs" <<'PROVIDER'
#!/bin/sh
set -eu
root=$(dirname "$0")
test "$(stat -c %a "$1")" = 600
cmp "$1" "$root/sample '한글'.shs"
printf '%s\n' "$1" > "$root/staged"
printf '<%s>\n' "$2" "$3"
exit 23
PROVIDER
chmod 700 "$d/shs"
arg="a'b c; \$(echo unsafe) 한글"
expect_code 23 run fixture "$script" "$arg" ''
printf '<%s>\n' "$arg" '' > "$d/expected"
cmp "$d/expected" "$d/out"
test -s "$d/staged"
test ! -e "$(cat "$d/staged")"
# Simulate failure to match the staged bytes by changing the host digest.
printf '#!/bin/sh\necho invalid\n' > "$d/sha256sum"
chmod 700 "$d/sha256sum"
expect_code 125 run fixture "$script" "$arg" ''
expect_code 2 exec -V true
expect_code 2 shell 'bad host'
expect_code 2 exec fixture
word="a'b c; \$(echo unsafe) 한글"
run exec fixture printf '<%s>\n' "$word" '' > "$d/actual"
printf '<%s>\n' "$word" '' > "$d/expected"
cmp "$d/expected" "$d/actual"
expect_code 37 exec fixture sh -c 'echo diagnostic >&2; exit 37'
grep -qx diagnostic "$d/err"
printf 'test -t 0 && echo PTY_""OK\nexit\n' | timeout 10 script -qec "$remote --config $d/client.conf shell fixture" /dev/null > "$d/pty"
grep -q 'PTY_OK' "$d/pty"
pin other
expect_code 255 exec fixture true
grep -q 'HOST IDENTIFICATION HAS CHANGED' "$d/err"
echo 'PASS Linux OpenSSH loopback'
