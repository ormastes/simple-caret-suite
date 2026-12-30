# bin/devhub does not start from a checkout of this repository

    $ sh bin/devhub wiki --help
    bin/devhub: line 5: .../scripts/lib/host-executable.shs: No such file or directory

`bin/devhub` reads `scripts/lib/host-executable.shs` and
`scripts/lib/simple-runtime-provenance.shs`. Both stayed in ormastes/simple when this
repository was split off (7ede189), so the launcher ends before it looks for a runtime.
`bin/devhub.cmd` does not read them. The DevHub program itself builds and runs.

Found because `wiki_backend_routing_spec.spl` started `bin/itf`, which is not here either.
That example now starts the program in `DEVHUB_SYSTEM_BIN`, as the other DevHub specs do.

Open: bring the two files here with the receipts the second one checks, or let the
launcher start a native DevHub program.
