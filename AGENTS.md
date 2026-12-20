# Repository ownership

This repository owns simple-caret-suite. Open product changes here. Preserve the package layout and follow the build and test instructions in [README.md](README.md).

- `src/app/llm_caret/` in `ormastes/simple` → `src/app/llm_caret/`
- `src/app/scv/` in `ormastes/simple` → `src/app/scv/`
- `src/app/orchestrator/` in `ormastes/simple` → `src/app/orchestrator/`
- `src/app/devhub/` in `ormastes/simple` → `src/app/devhub/`
- `src/app/dev_server/` in `ormastes/simple` → `src/app/dev_server/`

Keep product docs, tests, and tracking here. Use the SDK repository for shared SDK contracts, SDK-side integration tests, and release integration. Changes to its frozen compatibility copies follow the release maintenance and forward-port rules.

File product bugs, todos, and feature requests in this repository's [tracking databases](doc/08_tracking/README.md). For a transferred item, link the prior record and any evidence.
