# Remote shell and exec

Install the Caret source package on Linux with SPM and a self-hosted
Simple compiler on PATH. Point SIMPLE_PROJECT_ROOT at the absolute
path of a Simple release/1.0.0 source checkout containing src/runtime.

```sh
spm install simple-caret-suite --source --install-dir="$HOME/packages"
cd "$HOME/packages/simple-caret-suite"
sh tools/remote/build.sh
./remote shell lab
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
