# Better Firmware: instructions for AI agents

This project adapts Cortex UI to official OpenWrt Archer C6 V3 firmware. It is
experimental. The root README, feature matrix and known-issues file define the
current state. Do not describe simulation or compilation as hardware validation.

## Boundaries

- Work in the simulator by default. Never change the physical router, flash,
  reboot it, reset it, change its passwords or use real ISP credentials as part
  of development/testing. A physical installation is a separate task requiring
  the user's explicit approval of the exact image and installation plan.
- Never flash a Nokia image, change the C6 bootloader/factory/calibration
  partitions, use a force-upgrade flag, or bypass an image compatibility check.
- Do not publish stock backups, signing keys, tokens, real client identities,
  WAN addresses, serials or PPPoE credentials. Use documentation/test values.
- Do not publish an unsigned/untested build as a ready OTA release. Follow
  `docs/updates.md`. No autonomous update installation is implemented.
- Keep upstream copyright and licenses. Do not rename technical Cortex module
  paths just to change the product name. The visible project name is Better
  Firmware; Cortex and OpenWrt remain credited.

## Work locations and checks

Fetch the pinned dependency with `bash scripts/fetch-source.sh`. Do not change
`upstream/luci-cortex` to implement this port. Edit `port/files` and the overlay
generator. `overlay`, `.local`, `artifacts` and runtime reports are ignored output.
Use `preview/state.py` for simulator state; mutations must never be forwarded to
a router or executed as host/container networking commands. Only explicitly
allowed synthetic UCI configurations are editable.

Run simulator state tests, overlay generation, applicable WAN/VLAN mapper tests
and JS syntax checks for source changes. Compile changed ucode in the preview
container. For UI changes run the browser tests, compare visible labels, inspect
screenshots and check both page overflow and clipping inside cards/scroll areas.
Test 320, 375, 390, 768, 1024 and 1440px in light/dark modes. Record failures in
`docs/known-issues.md`; never report the full browser suite green if it failed.

After firmware changes, build the exact C6 profile, record manifest/BOM/checksums,
extract the actual SquashFS and compare custom file hashes. Size headroom is not
a measurement of runtime RAM or writable storage. Source pins and official
package manifests matter; do not silently substitute a newer OpenWrt release.

## Physical installation handoff

For the compatibility-only agent workflow and standard readiness report, read
`docs/agent-install.md`. Start here when invoked from the README prompt.

Read `docs/installation.md` before advising a beginner. Identify exact model,
hardware revision, region and stock firmware. Verify the official device-specific
installation/recovery instructions. Match board metadata and SHA-256 values.
Have wired access, a backup connection, stock recovery files and ISP details.
If stock acceptance/recovery is unknown, stop the installation stage and explain
what is missing; continue simulator work independently. Never invent a recovery
filename, address, partition layout or button sequence.

Factory images are initial-install candidates only for verified compatible stock
routes. Sysupgrade images are for an already compatible OpenWrt installation.
Before any approved install, back up configuration and check compatibility. The
C6's swconfig → DSA warning must not be overridden. Report exact resulting version
and observed connectivity after a hardware test; do not infer success from a
completed upload or a reboot.

## Contributing and updates

Use focused branches and PRs after the initial repository setup. Describe the
problem, change, tests and limitations. Update screenshots, feature status and
known issues when behaviour changes. Run CI before merging. Follow the signed
manifest, review and recovery gates in `docs/updates.md` for release work. Keep
the project suitable for a new user: clear status, plain messages and no claims
that unsupported TP-Link mesh protocols or hardware capabilities are available.
