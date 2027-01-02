# Remote shell and exec

Install the Caret source package on Linux with SPM and a self-hosted
Simple compiler on PATH. Point SIMPLE_PROJECT_ROOT at the absolute
path of a Simple release/1.0.0 source checkout containing src/runtime.

```sh
spm install simple-caret-suite --source --install-dir="$HOME/packages"
cd "$HOME/packages/simple-caret-suite"
sh tools/remote/build.sh
./remote shell lab
./remote workspace lab demo
./remote workspaces lab
./remote reconnect lab demo
./remote run lab ./report.shs "one argument"
./remote exec lab printf '%s\n' 'one argument'
```

Use an OpenSSH hostname or alias made of ASCII letters, digits, dots,
underscores and hyphens. Configure the user, port, address and identity
in trusted OpenSSH settings. Supply an alternative trusted configuration
with `./remote --config /absolute/path shell lab`. SSH configurations
can execute local commands. Verify and enroll the host key independently
before connecting.

The hosted CLI follows the [Caret host setup policy](../../src/app/llm_caret/workbench/host_setup.spl)
for strict checking and disabling automatic key updates. It disables
agent forwarding, port forwarding and connection reuse. OpenSSH at
/usr/bin/ssh owns the terminal and channel I/O. Shell requests a PTY
from a local terminal. Exec runs without a PTY, requires noninteractive
authentication and quotes each argument for a POSIX remote login shell.
It inherits stdin, stdout and stderr and returns the SSH status. Usage
errors return 2. SSH failures normally return 255. Avoid secrets in argv.

Run `sh tools/remote/smoke.sh ./remote` as an unprivileged Linux user
with a POSIX login shell, OpenSSH client and server, Python 3 and
util-linux script. The test uses disposable loopback keys and checks
literal arguments, remote status, stderr, PTY and host-key change denial.
It does not exercise the GUI, pane attachment, reconnect or non-Linux hosts.

## Running a local script on a trusted host

`remote run HOST SCRIPT [ARG ...]` uses a noninteractive, strict-host-key
SSH connection. Supply a trusted regular local file. The remote account
must have a POSIX login shell, sh, mktemp, cat, sha256sum, rm and the
[hosted SHS runtime](https://github.com/ormastes/simple/blob/release/1.0.0/src/app/shs/main.spl)
on its trusted PATH. The command returns 127 when SHS is unavailable.
There is no fallback to executing the script with another shell.

The client hashes the file and streams it through SSH stdin. The host
writes a private temporary file under /tmp, verifies the uploaded bytes,
then calls SHS with that path and the supplied arguments. A digest
mismatch returns 125. This comparison detects incomplete transfers and
changes between hashing and upload. It does not establish publisher
identity. Script stdin is at EOF. The working directory is the remote
login directory. Only the selected script is sent.

The host removes the temporary file at shell exit, including a failed
script or a handled hangup. Abrupt machine loss or an uncatchable kill
can leave a private file behind. The smoke test uses a recording SHS
provider to check staging permissions, exact bytes, argument boundaries,
nonzero status propagation, cleanup and rejection of a wrong digest.

### Qualify the hosted SHS runtime

Supply SHS_BIN to include a live provider in the loopback smoke. Use
`--shs-only` to require that provider and skip the recording adapter and
unrelated command checks. With SIMPLE_PROJECT_ROOT and the compiler set
up as above, build the runtime in the SDK checkout. The example keeps the
result in a private directory and does not alter the account's SSH settings.

```sh
out=$(mktemp -d "$HOME/.caret-shs.XXXXXX")
(
    cd "$SIMPLE_PROJECT_ROOT" || exit 1
    simple native-build --source src/app/shs --entry-closure \
        --entry src/app/shs/main.spl --output "$out/shs"
) && SHS_BIN="$out/shs" sh tools/remote/smoke.sh ./remote --shs-only
```

The live test requests the provider version over the authenticated session
before uploading either script. It compares complete output from a marker
and arithmetic expression, then checks a separate nonzero exit status.

#### Linux x86-64 receipt, 2027-01-02 KST

This local run used the SPM source install at
[15e9fff](https://github.com/ormastes/simple-caret-suite/commit/15e9fff3a07bad2b8157535d3a40592c6e629cbe)
and a separate native SHS build. Both used the rc.85 compiler with
[Simple release/1.0.0](https://github.com/ormastes/simple/commit/69a8847290c0c4dccd97c0367067a2ec9939378a).
The test ran as an unprivileged user with OpenSSH 10.2p1, disposable
Ed25519 keys, a pinned host key and a localhost-only SSH daemon.

| Check | Observed result |
| --- | --- |
| Provider over SSH | `shs 0.2 (SimpleOS Hosted Shell)` |
| Uploaded script | Exact lines `caret-runtime-check` and `42` from echo and `expr 19 + 23` |
| Uploaded `exit 31` | Local CLI returned 31 |
| Substitute provider `/bin/sh` | Version check rejected it before script execution |

Local executable digests use SHA-256.

| Executable | Digest |
| --- | --- |
| remote | `25eb2458d6f36c944b151ac9e7528860d735f5de01cf34d1e794237437bc425e` |
| shs | `25025603687f2d2ca996d43b577ac1d1542a700baaeb80aaa83262169fb24cf7` |

This receipt covers a hosted Linux loopback. Separate-machine SSH, a
SimpleOS guest and persistent smux attachment remain unqualified.

## Share one X11 display for viewing

On the Linux host, run `./remote share :0`, replacing :0 with your current
local X11 display number. Check that the entire display is safe to share,
including notifications and other windows. The command requires a matching
DISPLAY, prints one grant, then waits for a viewer. Keep this terminal open
and send the grant privately to the trusted viewer. Use Ctrl+C to stop.

On a Linux X11 viewer, run `./remote view lab GRANT`. Use a trusted OpenSSH
alias with a verified host key and noninteractive login to the same account
that started sharing. The grant selects one stream. Anyone with shell access
to that account already has wider privileges. Use this only between trusted
endpoints. Grant text can appear in command history and process listings.

The host uses a private FIFO under HOME. Capture starts when the SSH reader
connects. A second reader cannot claim the same grant. A session ends after
300 frames at a requested 5 frames per second, after a 90-second overall
deadline, or on disconnect. Start a new share to reconnect. A forced kill
can leave an inactive directory behind.

The Simple client invokes GStreamer through fixed Linux adapters. Motion JPEG
travels over the existing SSH channel. SSH stdin and X forwarding are disabled
on this route. The viewer has no input, clipboard, file or audio channel.
This is a low-rate X11 preview. Wayland, hardware codecs, remote control and
latency targets require separate qualification.

Install OpenSSH, GNU coreutils, Bash, GStreamer 1.0 tools and the base,
good and X11 plugins. The loopback test also needs xvfb-run, xauth, xsetroot
and the normal SSH smoke prerequisites.

```sh
sh tools/remote/smoke.sh ./remote --view-only
```

The January 2, 2027 Linux x86-64 checks used GStreamer 1.28.2 and OpenSSH
10.2p1. Two private 320×200 Xvfb displays with X TCP disabled showed a
red-to-blue change at the viewer's center pixel over authenticated loopback
SSH. The second viewer failed. A host process-group stop ended the viewer
within the three-second test budget and removed the grant. These tests did
not capture a physical desktop or measure frame rate.

## Persistent terminal workspaces

Use a trusted Linux host with /usr/bin/tmux, a verified OpenSSH alias and
noninteractive authentication. The workspace commands use a dedicated
per-user tmux socket named `caret-remote` and start the server with an
empty configuration. They leave the default tmux server alone.

1. Run `./remote workspace lab demo` from a terminal. It creates a named
   session. Existing names fail. Use letters, digits, underscores and
   hyphens, up to 48 characters. Do not start a name with a hyphen.
2. Use Ctrl+B then % to split into side-by-side panes. Ctrl+B then an
   arrow key moves between panes. Ctrl+B then d detaches.
3. Run `./remote workspaces lab` to list sessions when detached or after
   losing connectivity. SSH keepalives are requested every five seconds
   with three missed replies allowed. An SSH error leaves session state
   unknown. The client never replays commands or retries automatically.
4. Run `./remote reconnect lab demo`. Only the exact session name matches.
   A missing session is never recreated by reconnect. Check the host and
   session after reconnecting, especially if another client could have
   replaced a session under the same name. Exit each shell to end the
   session. A host restart or login cleanup policy can end sessions.

Run `sh tools/remote/smoke.sh ./remote --workspace-only` with tmux and
the SSH fixture dependencies above. On Linux x86-64 with OpenSSH 10.2p1
and tmux 3.6, a private loopback PTY resized from 24×80 to 34×112.
The remote shell reported 33×112 with one status row. OpenSSH's disconnect
escape interrupted the connection. A listing found the session, a prefix
failed to attach, and an exact reconnect recovered a shell variable.
Detach succeeded. A changed host key blocked a new attachment.

This workflow uses the host's tmux provider. It does not expose a smux
owner token or establish smux, Caret GUI pane or cross-host coverage.

## Grant one pointer action

The viewer remains read-only. The host can separately approve one move,
left click or drag on a trusted local X11 display. Use the same current CLI on
both ends, with Bash, util-linux flock and xdotool installed on the host.
Use a trusted account. Someone with SSH shell access to that account may
already have wider privileges. These grants limit the Caret action channel.

1. Start a share and connect the viewer as above. From another terminal on
   that same display, run `./remote grant-pointer :0 VIEW_GRANT move`.
   Replace :0 with the display being shared. Choose `click` only if you
   approve a single left click anywhere on that display.
2. Send the **new** token privately to the intended viewer. The original
   view token cannot authorize input. Press Ctrl+C in the grant terminal
   to revoke the pending action. An unused grant expires after 30 seconds.
3. From the viewer, run `./remote point lab POINTER_GRANT 120 80`.
   Coordinates are absolute host pixels measured from the upper-left of
   the display. For a click, the pointer moves there before button 1 fires.
   Grant text may appear in shell history and process listings.

A private FIFO pair carries a single coordinate request and its result.
The host checks the display, geometry, bounds and the reader lock held by
the live SSH stream. Losing the reader lock blocks dispatch. SSH loss
detection can take time. A click already accepted can finish after
revocation so the button can be released. If the connection fails before
acknowledgement, inspect the result locally before issuing another grant.
No open-ended button hold, persistent permission or automatic retry is
provided.

Run `sh tools/remote/smoke.sh ./remote --pointer-only` with xev and the
Xvfb fixture dependencies. Linux x86-64 loopback testing on two private
320×200 displays observed the requested movement and both button events.
The test rejected a view token, a reused grant, an off-screen coordinate,
a revoked grant and a request after the viewer disconnected. This evidence
does not cover a physical desktop, other operating systems or WAN timing.

### One drag with a host-selected start

On the host, select the start in absolute display pixels, for example
`./remote grant-pointer :0 VIEW_GRANT drag 33 44`. Grant this only when
pressing **and releasing** at that point is safe and a drop anywhere on
the display is acceptable. The viewer submits only the destination with
`./remote point lab POINTER_GRANT 88 71`. The same one-use, 30-second
limit applies. Only one grant may be pending or executing per view.
Ctrl+C cancels a pending grant.

The host validates bounds, then presses button 1 at the selected start,
moves directly to the destination and releases locally. It never waits for
a network button-up command. If it detects viewer loss after the press,
it skips the move and releases at the start. The application may interpret
that as a click. An action already in progress may complete before a loss
is detected. A killed provider or failed display can prevent cleanup.

Run `sh tools/remote/smoke.sh ./remote --drag-only` with the pointer
fixture dependencies. The Linux x86-64 loopback fixture checks the start
and end in X11 events, grant contention, replay and cancellation. It also
pauses the test provider after a real XTest press, ends the SSH viewer,
and verifies button release and unchanged pointer position at the start.
The test uses private Xvfb displays exclusively.

### Host-confirmed navigation key

The host can authorize one Left, Right, Up or Down arrow on a selected,
unfocused X11 window. This mode requires a live SSH viewer, an attended
host terminal, xprop and xwininfo in addition to the pointer prerequisites.
Use trusted desktops and applications only. Do not select a login prompt,
a password dialog, a terminal with sensitive data, or a window where an
arrow could trigger an unsafe operation.

1. On the host run `xwininfo -int`, select the intended application window
   and note its decimal window ID. Return focus to your terminal.
2. Run `./remote grant-key :0 VIEW_GRANT WINDOW_ID Right`, substituting
   your display, current view grant and window ID. Give the new one-use
   token to your trusted viewer. The host chooses both the target and key.
3. The viewer requests the action with `./remote key lab KEY_GRANT`.
4. Check the key, target ID and current window on the host. Type the exact
   confirmation shown on the host within 15 seconds to send one press
   and release. A wrong answer or Ctrl+C cancels it. The 30-second total
   grant deadline still applies.

The viewer cannot supply text, modifiers, key names or key sequences.
The host checks the live view lock and a temporary window property again
after confirmation. These checks help detect stale targets. They do not
protect against a malicious peer with control of the same X11 session
or account. Losing the viewer before confirmation blocks dispatch once
detected. An already accepted event may finish. Applications may ignore
synthetic events, so success confirms provider execution only.

`sh tools/remote/smoke.sh ./remote --key-only` uses two private Xvfb
displays and an xev test window. Linux x86-64 loopback tests observed
one directed synthetic Right press and release and rejected a wrong
confirmation, changed target marker, repeated request and loss of the
viewer during confirmation. No physical desktop was used.

### A bounded pointer movement stream

With a viewer already connected, run `./remote grant-motion :0 VIEW_GRANT 12`
from a terminal on the host display. The count is a limit from 1 to 60.
Share the resulting motion grant privately. This permits one SSH connection
to move the pointer on that entire display. Hover can activate controls.
Do not use the pointer or hold buttons locally while someone is moving it.

On the controller run `./remote motion lab MOTION_GRANT`. After `ready 12`,
enter absolute host pixels as one `X Y` pair per line, for example `40 35`.
Use one space and unsigned decimal coordinates without leading zeroes.
Read `moved 1` before submitting the next position. Submit only positions
on this channel. The command forwards its standard input to the trusted
host. It does not sample the controller's pointer, send button events,
interpret keystrokes or scale coordinates.

Press Ctrl+C at the host grant terminal to revoke. The controller can
close stdin to finish early. No second client or retry may reuse the grant.
The host validates the display geometry, bounds and viewer lock before
each move. Dispatches are spaced at least 100 ms apart. The stream ends
at the count limit, after five seconds without a new line, or when the
30-second grant expires. An in-flight move may finish before a disconnect
is detected. An error before acknowledgement leaves the position uncertain.

Run `sh tools/remote/smoke.sh ./remote --motion-only` with the pointer
fixture dependencies. Private Xvfb displays over Linux loopback SSH
verified movement and acknowledgements, rate limiting, exclusivity,
coordinate rejection, inactivity, host cancellation, controller EOF and
loss of the viewer. The fixture observed no button presses. Physical
desktop, WAN responsiveness and smux integration remain unqualified.

### Find, split and select terminal panes

Use the dedicated tmux workspace above. Run the following commands from
a second terminal or after detaching. Replace PANE_REF with the first
field of a row returned by `panes` or `split`.

```sh
./remote panes lab demo
./remote split lab demo right
./remote split lab demo below
./remote pane lab demo PANE_REF
```

`panes` lists every window in the exact named session. Each row gives
a numeric reference, window and pane indices, two activity flags and the
pane size in terminal cells. A pane can be active within a background
window. Listing omits titles, command lines and scrollback.

`split` starts a new shell beside or below the active pane and leaves it
detached. It returns the new row. If the connection drops, list panes
before retrying to avoid a duplicate. `pane` opens an **interactive**
terminal and selects the requested pane. Other clients sharing that
session may see the selection change. Use Ctrl+B then d to detach.

The reference combines the server PID, session creation time and the
tmux session, window and pane IDs. The host checks exact membership again
before attaching and returns status 3 for a missing reference within an
existing session. A reference is a selector, never a credential. List
again after a restart or layout change. Concurrent changes between the
membership check and tmux attachment can still interrupt selection.

Run `sh tools/remote/smoke.sh ./remote --panes-only` with the workspace
prerequisites. On Linux x86-64, OpenSSH 10.2p1 and tmux 3.6, an isolated
loopback fixture checked metadata-only listing, both splits and PTY
selection. It rejected a partial name, a reference from another session
and the old reference after a pane was closed and replaced. This is the
hosted terminal CLI. Native smux and graphical pane integration remain
separate.

### Pick a pane from a terminal

Run `./remote pick lab demo` in a Linux terminal with the workspace
prerequisites above. The host and exact workspace appear above a numbered
page of up to nine panes. Each row shows the window and pane numbers,
dimensions and selection state. The picker omits commands, titles and
scrollback. It reads a snapshot on entry and when you request a refresh.

Enter a displayed number and press Enter to attach interactively. The
numbers are local to the current page. Wait for the selected terminal
before typing into it. Use Ctrl+B then d to detach.

| Key and Enter | Action |
| --- | --- |
| n or p | Next or previous page |
| r | Reload pane identities and return to the first page |
| q or EOF | Leave without attaching |

The picker rejects malformed listings and lists over 512 panes. Use
`./remote panes lab demo` for larger sessions. It discards queued terminal
input before opening the interactive SSH connection and passes the stored
pane reference to the same host-side membership check as `remote pane`.
A replacement in the same displayed slot does not inherit the selection.
Status 3 means the pane could not be selected safely. Refresh or reopen
the picker. Attachment changes focus for clients sharing that session.

Run `sh tools/remote/smoke.sh ./remote --picker-only` to exercise the
isolated loopback fixture. Linux x86-64 with OpenSSH 10.2p1 and tmux 3.6
covered paging over 11 panes, explicit refresh, title exclusion, cancel,
replacement rejection, exact second-page attachment and detachment. An
isolated input sink received a line typed after attachment and no extra
line pasted with the menu selection.

## Share one X11 window without Caret input

Run `xwininfo -int` locally and select the intended visible window.
Review its contents and any child controls. In a host terminal run
`./remote share-window :0 WINDOW_ID` with the displayed decimal ID
and the current display number. Give the resulting one-use grant privately
to a trusted viewer. The viewer uses `./remote view lab GRANT`.
Stop sharing with Ctrl+C. The display share's time and frame limits apply.

This mode requires xwininfo and xprop on the host. It rejects an empty
ID, the desktop root and windows on a different X screen. A temporary
property on the selected window distinguishes a replaced target while
the grant is pending. When a reader connects, the host checks that marker
and visibility before starting GStreamer with the explicit XID. The
window grant cannot authorize Caret pointer, motion or key actions.

Use trusted Linux X11 endpoints. The marker is checked at connection
time. XIDs can be reused and X11 does not isolate other clients on the
same display. Keep unrelated windows and sensitive content clear of the
shared area. Occlusion behavior depends on the X server and compositor.
Close the viewer and issue a fresh grant after an application restart.
Destroying the shared window can end the provider with a BadWindow error.

Run `sh tools/remote/smoke.sh ./remote --window-only` with the SSH and
Xvfb prerequisites. Linux x86-64 loopback tests with GStreamer 1.28.2
showed the selected 200×120 red window on the viewer. The private host
desktop was 320×200 and green. A blue overlapping window produced black
occluded pixels in this fixture. Input requests were refused, loss of
the pending identity marker produced zero bytes and destroying the
selected window closed the stream. This does not qualify a physical
desktop or promise obscured-pixel privacy on another X server.
