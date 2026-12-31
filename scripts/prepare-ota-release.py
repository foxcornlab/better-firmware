#!/usr/bin/env python3
"""Prepare byte-identical signed-release inputs. Does not sign, publish or flash."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import time

BOARD = "tplink,archer-c6-v3"
PROFILE = "tplink_archer-c6-v3"
TARGET = "ramips/mt7621"
LIMIT = 16_121_856

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def prepare(version, profiles, image, bundle, commit, out, now, days):
    if version.get("board") != BOARD or version.get("target") != TARGET or version.get("schema") != 1:
        raise ValueError("wrong release target")
    seq, epoch, tag = (version[x] for x in ("release_sequence", "config_epoch", "tag"))
    if type(seq) is not int or not 1 <= seq <= 2_147_483_647 or type(epoch) is not int or not 1 <= epoch <= 2_147_483_647:
        raise ValueError("invalid sequence or configuration epoch")
    if not re.fullmatch(r"v(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})", tag):
        raise ValueError("release must use a stable numeric version tag")
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("exact source commit required")
    if not 1 <= days <= 90:
        raise ValueError("validity must be 1–90 days")
    if profiles.get("target") != TARGET:
        raise ValueError("wrong ImageBuilder output target")
    profile = profiles["profiles"][PROFILE]
    if BOARD not in profile["supported_devices"] or not image.name.endswith("-tplink_archer-c6-v3-squashfs-sysupgrade.bin") or "-better-firmware-" not in image.name:
        raise ValueError("expected Better Firmware Archer C6 v3 sysupgrade only")
    records = [i for i in profile["images"] if i["name"] == image.name and i["type"] == "sysupgrade"]
    size, sha = image.stat().st_size, digest(image)
    if len(records) != 1 or records[0]["sha256"] != sha or records[0]["size"] != size:
        raise ValueError("image does not match the recorded build")
    if not 1_048_576 <= size <= min(LIMIT, profile["file_size_limits"]["image"]):
        raise ValueError("image outside supported size")
    if not bundle.name.endswith(".tar.gz") or bundle.stat().st_size == 0:
        raise ValueError("reviewed corresponding-source archive required")
    asset = f"better-firmware-{tag}-{PROFILE}-sysupgrade.bin"
    manifest = {
        "schema": 1, "board": BOARD, "target": TARGET, "channel": "stable",
        "kind": "sysupgrade", "config_epoch": epoch, "tag": tag, "release_sequence": seq,
        "asset": asset, "bytes": size, "sha256": sha, "source_commit": commit,
        "source_bundle": "better-firmware-corresponding-source.tar.gz",
        "source_sha256": digest(bundle), "issued_at": now, "expires_at": now + days * 86400,
    }
    out.mkdir(mode=0o700)
    shutil.copyfile(image, out / asset)
    shutil.copyfile(bundle, out / manifest["source_bundle"])
    (out / "better-firmware-ota.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("version", "profiles", "image", "source-archive", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--source-commit", required=True)
    p.add_argument("--valid-days", type=int, default=90)
    a = p.parse_args()
    m = prepare(json.loads(a.version.read_text()), json.loads(a.profiles.read_text()), a.image,
                a.source_archive, a.source_commit, a.output, int(time.time()), a.valid_days)
    print(m["tag"], m["asset"], m["sha256"])

if __name__ == "__main__":
    main()
