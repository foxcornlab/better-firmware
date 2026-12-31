# Agent-assisted install readiness

Use this workflow to identify a candidate image and prepare a human-reviewed
installation plan. This is not an unattended installer. Start with the
[US v3.20 hardware test record](validation/archer-c6-us-v3.20.md) and check
whether the tested build and installation route apply to your device.

## 1. Identify the device without touching it

Ask the owner to read the router label and firmware screen. Record the exact
model, hardware revision, region, current firmware, and whether it is stock
TP-Link firmware or OpenWrt. Do not request serial numbers, ISP credentials,
private addresses, or an uploaded stock backup. Archer C6 V3 is the only
target; an Archer C60 or other C6 revision is a stop, not a close match.

## 2. Check the route and candidate

- Read [AGENTS.md](../AGENTS.md), the [installation guide](installation.md),
  [known issues](known-issues.md), and the
  [official OpenWrt device page](https://openwrt.org/toh/tp-link/archer_c6_v3).
  Verify the instructions for the exact revision and region.
- If there is a verified route, locate the immutable GitHub Actions run from
  [Firmware builds](../README.md#firmware-builds). Record the source commit,
  run URL, filename, image format, board identifier and OpenWrt base.
- Inspect the artifact's `profiles.json` and `sha256sums`. Verify the exact
  file locally with SHA-256. A matching checksum establishes file integrity,
  not authenticity of a third-party download or hardware validation.
- Use a factory image only as a candidate for a verified stock installation
  route. Use sysupgrade only for an already compatible OpenWrt installation.
  Check the swconfig-to-DSA migration warning. Never use override flags.

## 3. Hand the decision back to the owner

Confirm a wired connection and fallback internet path, an offline stock
backup, the exact recovery procedure and stock image, and the ability to
re-enter the ISP settings privately. Do not reboot, reset, change settings,
or upload an image during the check.

Return the following:

| Field | What to report |
| --- | --- |
| Verdict | **READY FOR REVIEW** only if the exact route, image and recovery prerequisites are verified; otherwise **STOP** with missing evidence |
| Device | Exact model, revision, region and current firmware |
| Candidate | Build URL, commit, filename, image type, board metadata and SHA-256 result, or “none verified” |
| Recovery | Verified recovery source, wired setup, backups and connectivity fallback |
| Remaining uncertainty | Hardware testing, stock acceptance, migration or other gates that still apply |
| Next decision | What the owner should review before separately approving any installation |

Stop on a model or region mismatch, missing checksums, unknown stock
acceptance, missing recovery evidence, or lack of wired access. If anything
suggests a different model, identify the official profile instead of trying
the C6 image. Never mistake a public UI preview for a hardware test.

## Ask an agent to help

Copy this into a coding agent with access to a local copy of the repo, or
ask it to clone the repo first. Start with a compatibility report, not a flash.

```text
Help me assess Better Firmware for my router:
https://github.com/foxcornlab/better-firmware

Read AGENTS.md and docs/agent-install.md. First ask for the exact model,
hardware revision, region, and current firmware from the router label and UI.
Do not ask for passwords, serial numbers, or a public upload of my backup.

Verify the device against official OpenWrt documentation and the build metadata.
Explain whether any factory or sysupgrade image applies. Check the artifact's
SHA-256, and give me a wired-access, backup, and recovery checklist. Flag
anything untested or missing and return READY FOR REVIEW or STOP with reasons.

Do not connect to, change, reboot, or flash my router. Any installation is a
separate decision after I review the exact image and recovery plan.
```
