# Fleet network boot guide

Boots seats from the network, keeps their OS and game images, uses a local SSD
when there is one, and proves a reset before a seat is reused.

`FLEET="simple run src/app/orchestrator/fleet/main.spl"`, `ROOT=/srv/fleet`.
A complete document to copy: `test/fixtures/fleet/venue.sdn`.

## Set up

1. Run `tgtd`, a static HTTP server on `$ROOT/objects`, and dnsmasq, all on the
   isolated boot network. `ROOT` should be on XFS or Btrfs for `cloneMode: reflink`.
2. `$FLEET fleet-init $ROOT`, then `$FLEET fleet-apply $ROOT fleet.sdn`.
3. `$FLEET fleet-render $ROOT dnsmasq /srv/tftp > /etc/dnsmasq.d/fleet.conf`.
4. `$FLEET fleet-serve $ROOT 10.77.0.1 8069 --plaintext-boot-network`.
5. Put a 32..64 character random key in each host's `agentKeyFile` and in the seat.

After a target daemon restart, run `fleet-restore $ROOT`.

## Boot modes and local storage

| mode | OS | games | localStorage |
|---|---|---|---|
| `local_ssd` | SSD | SSD | `required` |
| `local_os_virtual_games` | SSD | iSCSI | `required` |
| `diskless` | iSCSI | iSCSI | `forbidden` |
| `diskless_local_games` | iSCSI | SSD if present, else iSCSI | `optional` or `required` |
| `recovery` | RAM | none | any |

Local games need a disk with `role: managed_game_library`, named by serial, WWN or
NVMe id. The seat reports the disks it finds; if the library disk is gone, the
next allocation serves the same game revision from the pool. One
`fallbackProfileRef` may name a prequalified fallback.

## Lease, reset, reuse

```
fleet-prepare $ROOT seat-01 lease-7 12 default op-100   # preparing (or ready)
fleet-drain   $ROOT seat-01 lease-7 12                  # seat signs "stopping"
fleet-reset   $ROOT seat-01 lease-7 12 op-101           # fence, delete, new clone
fleet-status  $ROOT                                     # clean, or why not
```

The generation must grow with every lease. Repeating a command with the same
operation id is safe. `--force-fence` cuts a seat that no longer answers and may
lose its unsaved data. A `quarantined` seat shows its `reason`; repair it, then
`fleet-reset`.

## Images

```
fleet-image-import   $ROOT release.sdn          # verifies SHA-256, never overwrites
fleet-image-promote  $ROOT seat-os 2 canary     # only hosts with canary: true
fleet-image-promote  $ROOT seat-os 2 active     # needs a signed canary boot
fleet-image-rollback $ROOT seat-os
fleet-image-verify   $ROOT                      # re-hash; damaged ones are withdrawn
fleet-image-retire   $ROOT seat-os 1; fleet-image-gc $ROOT
```

Running seats keep their revision until their next allocation.

Run `fleet-pool-check $ROOT` from a timer. It ends with 1 when free space is
below the pool's `minFree`: retire old images, or reset idle seats.

## Power

`fleet-power $ROOT seat-01 observe|on|graceful_off|graceful_restart|boot_once_network|force_off`.
Results: `VerifiedOn`, `VerifiedOff`, `Pending`, `OffUnconfirmed`, `Failed`,
`Unknown`. A shutdown by SSH alone is always `OffUnconfirmed`. `force_off` needs
`--maintenance`. Credentials are files: a curl config (`user = "..."`, `digest`,
`cacert`) for AMT/DASH/Redfish, a password file for IPMI (user `simple-fleet`), a
private key plus `<key>.known_hosts` for SSH.

## Seat receipt

`POST /observe`, one `name=value` per line: `host epoch generation nonce state
boot_id image disks games residue`, optional `os_sha256`, and last `hmac`, which is
HMAC-SHA256 with the seat key over all earlier lines. `state` is `booted` or
`stopping`. A seat learns of a drain from `GET /boot/<mac-with-dashes>.plan`.
`scripts/check/fleet_lab/seat_init.shs` is a working Linux example.

## Evidence

- Specs: `test/01_unit/app/orchestrator/fleet/`.
- Lab: `FLEET_LAB_ROOT=<unpacked packages> sh scripts/check/check-fleet-netboot-qemu.shs`
  boots seats through OVMF, iPXE, HTTP and iSCSI.
  CI repeats it in `.github/workflows/fleet-boot.yml` with the native command.

Not verified: Windows seats, any physical board, AMT/DASH/Redfish/IPMI hardware,
Secure Boot, dnsmasq on a real LAN (syntax only), reflink pools, more than one seat
on one controller, and boot-storm performance. Open rows are in
`doc/08_tracking/todo/todo_db.sdn` (area `orchestrator-fleet`).
