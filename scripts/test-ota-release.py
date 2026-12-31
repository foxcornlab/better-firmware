#!/usr/bin/env python3
"""Test release preparation without signing or publishing."""
import importlib.util
from pathlib import Path
import tempfile

spec = importlib.util.spec_from_file_location("prepare_ota", Path(__file__).with_name("prepare-ota-release.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    image = root / "openwrt-better-firmware-dev-ramips-mt7621-tplink_archer-c6-v3-squashfs-sysupgrade.bin"
    image.write_bytes(b"\0" * 1_048_576)
    bundle = root / "reviewed.tar.gz"
    bundle.write_bytes(b"test fixture, not corresponding source")
    version = dict(schema=1, board=m.BOARD, target=m.TARGET, config_epoch=1, release_sequence=2, tag="v0.2.1")
    profiles = {"target": m.TARGET, "profiles": {m.PROFILE: {"supported_devices": [m.BOARD], "file_size_limits": {"image": m.LIMIT}, "images": [{"name": image.name, "type": "sysupgrade", "sha256": m.digest(image), "size": image.stat().st_size}]}}}
    result = m.prepare(version, profiles, image, bundle, "a"*40, root/"out", 1_800_000_000, 2)
    assert m.digest(root/"out"/result["asset"]) == result["sha256"]
    assert m.digest(root/"out"/result["source_bundle"]) == result["source_sha256"]
    assert result["expires_at"] - result["issued_at"] == 2*86400
    for settings, ttl in [(dict(tag="v0.2.1-rc1"),2), (dict(board="other"),2), (dict(release_sequence=0),2), ({},91)]:
        try:
            m.prepare({**version, **settings}, profiles, image, bundle, "a"*40, root/"bad", 1_800_000_000, ttl)
        except ValueError:
            assert not (root/"bad").exists()
        else:
            raise AssertionError("invalid manifest accepted")
    image.write_bytes(b"tampered")
    try:
        m.prepare(version, profiles, image, bundle, "a"*40, root/"bad", 1_800_000_000, 2)
    except ValueError:
        assert not (root/"bad").exists()
    else:
        raise AssertionError("mismatched image accepted")
print("Signed-release packaging input checks passed.")
