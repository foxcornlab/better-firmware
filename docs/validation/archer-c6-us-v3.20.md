# Archer C6 US v3.20 hardware test

**Result:** The maintainer reported Better Firmware working on a physical
TP-Link Archer C6 **US v3.20** on 2026-12-31. The initial install, boot, wired
management and first-run setup were completed on this unit.

| Item | Tested value |
| --- | --- |
| Image | Better Firmware v0.2.0 candidate |
| Source | [`2a44c17`](https://github.com/foxcornlab/better-firmware/commit/2a44c174b8c8eb2fc62525c829316eca33ee7fcf) |
| Base | OpenWrt 25.12.7, Linux 6.12.122 |
| Profile | `ramips/mt7621`, `tplink_archer-c6-v3` |
| Previous firmware on this unit | TP-Link 1.0.16 Build 20230828 rel.44667(5553) |
| Candidate factory image SHA-256 | `807e0c0738f78f55f2712fe0a3762f588d22fc765a26ecf800499336f7699b67` |

During bring-up, the Archer saw intermittent Ethernet carrier at the ISP's
fiber terminal and a separate PPPoE authentication refusal when a link was
available. The maintainer later reported normal operation; the exact change
that restored service was not recorded. If the WAN port shows **Not
Connected**, troubleshoot Ethernet link before changing PPPoE settings.

This result covers the listed build and unit. It does not validate other
hardware revisions, signed OTA installation, a full stock rollback, or
long-duration throughput and stability.
