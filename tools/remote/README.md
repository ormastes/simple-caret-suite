# Remote shell and exec

Install the Caret source package on Linux with SPM and a self-hosted
Simple compiler on PATH. Point SIMPLE_PROJECT_ROOT at the absolute
path of a Simple release/1.0.0 source checkout containing src/runtime.

```sh
spm install simple-caret-suite --source --install-dir="$HOME/packages"
cd "$HOME/packages/simple-caret-suite"
sh tools/remote/build.sh
./remote shell lab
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

Set SHS_BIN to an absolute hosted SHS executable to also test a live
script with the installed runtime in the loopback fixture.
