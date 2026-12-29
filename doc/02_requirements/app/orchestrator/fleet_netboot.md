# Fleet network boot: requirements

Source: "Simple Orchestrator and PC bang server design" (2026-12-29), sections on
network boot, optional local storage, reset, power and image maintenance.

| ID | The system shall |
|---|---|
| REQ-FLEET-DOC-001 | refuse, with field path and line, a fleet document that is ambiguous, unsafe to render, or names one MAC/address/disk/key twice |
| REQ-FLEET-DOC-002 | refuse an OS image that is not cloned per host, and image command lines that set `simple.*` |
| REQ-FLEET-BOOT-001 | mark a seat `ready` only after a receipt signed by that seat for this epoch and generation |
| REQ-FLEET-DHCP-001 | answer network boot only for enrolled MACs, in proxy or authoritative mode |
| REQ-FLEET-HTTP-001 | serve only generated per-host files and accept only signed receipts |
| REQ-FLEET-STORAGE-001 | identify disks by serial/WWN, and honour `forbidden`, `optional`, `required` local storage |
| REQ-FLEET-STORAGE-002 | fail a pool check when free space is below `minFree` or cannot be read |
| REQ-FLEET-RESET-001 | reset by drain, fence, delete, fresh clone and fresh boot, never by cleaning files in place |
| REQ-FLEET-RESET-002 | ignore unauthentic or stale receipts, and quarantine on honest residue, wrong image, missing game or no restart |
| REQ-FLEET-FENCE-001 | delete a volume only after its target is observed gone |
| REQ-FLEET-OP-001 | resume an operation by ID, and refuse the ID with a different intent |
| REQ-FLEET-IMAGE-001 | promote over a live revision only with a canary boot; keep pinned and channelled revisions |
| REQ-FLEET-IMAGE-002 | verify imports and stored objects by SHA-256, withdraw damaged revisions, boot the declared fallback |
| REQ-FLEET-POWER-001 | request OS shutdown per provider and never turn it into a forced power-off |
| REQ-FLEET-POWER-002 | report off only when a controller observed it |
| REQ-FLEET-POWER-003 | wake a seat with a wake-on-LAN packet when its provider is `wol` |
