# bin/devhub does not start from a checkout of this repository

State: fixed in the source, open until `devhub_launcher_spec.spl` has passed in CI.

    $ sh bin/devhub wiki --help
    bin/devhub: line 5: .../scripts/lib/host-executable.shs: No such file or directory

`bin/devhub` read `scripts/lib/host-executable.shs` and
`scripts/lib/simple-runtime-provenance.shs`. Both stayed in ormastes/simple when this
repository was split off (7ede189), so the launcher ended before it looked for a runtime.
CI did not show it: `scripts/ci/run_specs.shs` adds the `scripts/lib` of Simple.

Fix (owner decision 2026-12-30: do not copy the two files): the launcher starts a native
DevHub program, as `bin/caret` does. It takes `DEVHUB_NATIVE_BIN`, else `bin/simple-devhub`,
the name release.yml packs, else `build/bootstrap/caret-package/simple-devhub`. Without one
it ends with 127 and one line with the build command.

Other files in `bin/`, checked the same day:

- `caret`, `cs`, `caret_suite`: read nothing from `scripts/lib`. They do not know the
  names `simple-caret` and `simple-caret-studio` that release.yml packs.
- `devhub.cmd`: reads no missing script, but knows no native DevHub program. It starts a
  Simple runtime with a receipt, and this repository holds none.
- `smux`, `smux.cmd`: start `src/app/hosted_apps/smux_client.spl`, which is in
  ormastes/simple, with `bin/simple`. They cannot work from this repository alone.
- `cs.cmd`, `caret_suite.cmd`: end in `bin\simple.cmd`, which is not here, if they find no
  native program.
- The native release archive holds the programs but no launcher; the noarch archive holds
  the launchers but no program.
