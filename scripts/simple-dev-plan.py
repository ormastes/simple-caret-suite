#!/usr/bin/env python3
"""Render a Caret launch plan from one item 2 build/check receipt on stdin."""
import argparse
import json
import re
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("host", "worker", "worker-arch", "controller", "uid", "snapshot", "revision"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    receipt = sys.stdin.read(513)
    match = re.fullmatch(
        r"row=([a-z0-9-]+) platform=(linux/(?:arm64|amd64)) config_id=(sha256:([0-9a-f]{64}))\n?",
        receipt,
    )
    if not match:
        parser.error("expected one item 2 receipt for a Linux guest image")
    row, platform, config_id, digest = match.groups()
    cpu = platform.split("/")[1]
    rows = {
        "linux": {"linux-" + cpu},
        "mac": {"mac-" + cpu, "linux-" + cpu},
        "windows": {"linux-" + cpu},
    }
    if row not in rows.get(args.host, set()):
        parser.error("item 2 row does not match the requested host and Linux guest")
    arches = {"arm64": {"aarch64", "arm64"}, "amd64": {"x86_64", "amd64"}}
    if args.worker_arch not in arches[cpu]:
        parser.error("worker architecture disagrees with the image")
    if not all(re.fullmatch(r"[A-Za-z0-9_-]{1,128}", s) for s in (args.uid, args.controller, args.worker)):
        parser.error("invalid controller, worker, or request UID")
    if args.worker in ("local", args.controller):
        parser.error("specify a distinct remote worker")
    if not re.fullmatch(r"[0-9a-f]{64}", args.snapshot) or not re.fullmatch(r"[0-9a-zA-Z_./-]{1,256}", args.revision):
        parser.error("invalid project snapshot digest or revision")
    fields = dict(version=1, kind="caret-launch-plan-v1", groupId="simple-dev-manual",
                  rowIndex=0, requestUid=args.uid, controllerId=args.controller, workerId=args.worker,
                  autoPlace=False, environmentKind="container", imageRef=config_id, imageDigest=digest,
                  imageArch=args.worker_arch, projectSnapshotDigest=args.snapshot, revisionRef=args.revision,
                  patchDigest="", role="reviewer", provider="codex-manual", profileRef="",
                  cpuMillis=500, memoryMib=512, ptyCols=80, ptyRows=24)
    # Use the inline dictionary syntax consumed by caret_launch_plan_decode_v1.
    print("{" + ", ".join(f"{key}: {json.dumps(value)}" for key, value in fields.items()) + "}")


if __name__ == "__main__":
    main()
