# Fleet network boot: architecture

```
fleet.sdn ─decode→ contract ─┐
image.sdn ─import→ image ────┼→ boot plan ─→ volume (tgtd) ─→ iPXE script ─→ seat
state.sdn ←──────── host lifecycle ←──────── signed receipt ←───────────────┘
```

`src/app/orchestrator/fleet/`: `contract` and `boot` are pure; `image`, `volume`,
`power` and `service` own one kind of effect each; `host` owns the state machine;
`command` is the CLI. `fleet/main.spl` is a fleet-only entry for a site controller.

## Decisions

1. **Own state document, not the distributed-operation journal.** The plan asked
   for the existing journal. That journal binds each record to dispatch approval
   digests and signing keys that a one-box venue does not have. Fleet state is one
   SDN document, published by fsync+rename. Move to the journal when a second
   controller needs to write.
2. **One exclusive file lock (exception to lockless-by-default; owner:
   orchestrator).** Commands are separate processes that change one document and
   one target daemon. The kernel releases the lock if a command dies.
3. **Native data plane.** Simple decides names, access and order; `tgtd` moves
   blocks and any static HTTP server serves `<root>/objects`.
4. **Address-only iSCSI binding.** `tgtd` admits a client matching the name list
   OR the address list, and a name is only a claim. The QEMU lab caught this: with
   a name bound, a seat opened another seat's volume.
5. **Epoch in the target name.** Each allocation gets a new target, clone and
   nonce. An old lease has nothing left to name.
6. **API version stays `v1alpha1`.** The plan's examples say `v1`; the SDK decoder
   accepts only `v1alpha1` and fleet documents share it.

## Trust limits

Scripts travel in plaintext, so the boot VLAN must be isolated. Receipts prove
possession of the seat key, not the integrity of a rooted seat. Address binding is
as strong as the switch: use port security.
