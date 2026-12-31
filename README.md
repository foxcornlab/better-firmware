# Better Firmware for TP-Link Archer C6 V3

Better Firmware is an unofficial firmware for the TP-Link Archer C6 V3,
built on OpenWrt with the [Cortex interface](https://github.com/dtechterminal/luci-cortex).

**Tested on a physical Archer C6 US v3.20.** The maintainer installed the
v0.2.0 candidate, booted into Better Firmware, completed initial setup and
reported the firmware working. See the [hardware test record](docs/validation/archer-c6-us-v3.20.md)
for the tested build and what that result covers.

Base: OpenWrt **25.12.7**, `ramips/mt7621`, `tplink_archer-c6-v3`, kernel 6.12.122.
This is not a TP-Link release.

| Start here | What you get |
| --- | --- |
| [Find firmware builds](#firmware-builds) | Factory and sysupgrade images, package manifests, and checksums |
| [Follow the illustrated walkthrough](docs/walkthrough.md) | Install, run first-time setup, and update step by step |
| [Read the installation guide](docs/installation.md) | Check your exact hardware and prepare wired access and recovery |
| [Run the agent compatibility check](#ask-an-agent-to-help) | A copyable prompt for an install readiness report, not an automatic flash |
| [View the interface gallery](docs/screenshots.md) | Light and dark themes on desktop and phone |

## Interface

[![Better Firmware dashboard in light mode](docs/screenshots/current/dashboard-light-desktop.png)](docs/screenshots/current/dashboard-light-desktop.png)

| Wi-Fi · light | Internet · light |
| --- | --- |
| [![Wi-Fi channels and radios in light mode](docs/screenshots/current/wifi-light-desktop.png)](docs/screenshots/current/wifi-light-desktop.png) | [![Internet settings in light mode](docs/screenshots/current/internet-light-desktop.png)](docs/screenshots/current/internet-light-desktop.png) |

[Full screenshot gallery](docs/screenshots.md) · [First-run setup guide](docs/installation.md#first-sign-in-and-setup)

## Firmware builds

For available images, see [GitHub Releases](https://github.com/foxcornlab/better-firmware/releases).
To find a specific continuous-integration build, open
[Better Firmware C6 build](https://github.com/foxcornlab/better-firmware/actions/workflows/build.yml),
select a successful run, and download its `better-firmware-development-…` artifact.
GitHub sign-in is required for artifact downloads. Artifacts expire after 14 days;
use the [source build instructions](#source-and-build) if no recent run is available.

The archive contains the factory and sysupgrade images, build metadata,
package manifests and checksums. These images are not interchangeable: a
factory image is only a candidate for a verified compatible stock installation
route; a sysupgrade image is intended for an already compatible OpenWrt system.
Read the [device and recovery checklist](docs/installation.md) before handling
either image. A successful build and matching checksum do not establish that
your router accepts the image.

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

## Interface and features

- Cortex dashboard, topology, clients, ports, Wi-Fi and WAN settings with TP-Link
  branding; standard LuCI remains available for advanced operations.
- PPPoE/DHCP/static WAN, generic VLAN/network/firewall controls, WireGuard,
  adblock-fast, nlbwmon and collectd/RRD history in RAM.
- Editable adblock list selection in Cortex. Disabled initially; begin with one
  small list and measure real memory before adding more. DNS blocking does not
  remove every advertisement or prevent clients using encrypted DNS elsewhere.
- Responsive dashboard tables wrap at available card width. Channel plans scroll
  within each band so the remaining channels stay reachable on phones.
- Experimental **802.11s mesh** controls with SAE encryption and a fixed channel.
  Mesh is off by default. The image substitutes `wpad-mesh-mbedtls` for the basic
  variant. Enabling on hardware requires driver-reported mesh support and peer
  testing. It does **not** join TP-Link OneMesh, EasyMesh or Deco. See
  [mesh setup and limits](docs/mesh.md).
- Signed GitHub OTA: background release discovery, verified download and
  staging, then an explicit install and reboot approval. Installation stays
  locked until physical recovery is verified. See the [OTA and release guide](docs/updates.md).

Phone/VoIP, GPON provisioning, Nokia IPTV provisioning, TR-069, NAS and the
Nokia dual-slot installer/updater are excluded. Generic VLAN/multicast controls
remain for Ethernet networking. Heavy optional backends such as Snort, Tailscale,
AmneziaWG, Channel AI and multi-WAN orchestration are not included.

## Source and build

`bash scripts/fetch-source.sh` retrieves Cortex commit
`87d3c976cd79a0d068c232b141f03d5b40533a49`. The complete port adaptations live
in `scripts/prepare_overlay.py` and `port/files`; `overlay` is generated.
The Nokia firmware/kernel/installer is not used.

```sh
bash scripts/fetch-source.sh
python3 scripts/fetch-imagebuilder.py
python3 scripts/prepare_overlay.py
docker build --platform linux/amd64 -f Dockerfile.builder -t c6-builder .
docker run --rm --platform linux/amd64 -v "$PWD:/project" c6-builder bash /project/scripts/build-image.sh
```

Build in Linux storage, not a case-insensitive macOS build directory. The Docker
recipe keeps build output inside the Linux container and copies final images
into `artifacts`. Repeated local builds may use a named volume owned by uid 1000.
The source checks workflow runs on pushes/PRs. The firmware workflow builds
review artifacts on relevant main changes or manual dispatch. It does not publish
or install OTA releases.

Outputs include factory/sysupgrade images, package manifest, CycloneDX BOM,
profiles, SHA-256 checksums and the custom file manifest. Feeds can change over
time; a pinned ImageBuilder alone does not guarantee future bit-identical builds.
Record the exact package inputs for a release. Factory and sysupgrade formats
serve different installation stages; a successful build is not stock firmware
acceptance proof. No flash command is executed by these workflows.

The last local development build was 9.633 MiB factory / 9.626 MiB sysupgrade,
within the official profile's 15.375 MiB limit. Actual free RAM/writable storage
and hardware performance are unmeasured. Local results are under `reports`;
GitHub Actions attaches its own results to each workflow run.

## Test and contribute

Read [CONTRIBUTING.md](CONTRIBUTING.md). Core host checks:

```sh
python3 -m unittest discover -s preview -p 'test_*.py'
python3 scripts/prepare_overlay.py
python3 scripts/test-unit.py
```

With the preview running and Python Playwright/Chromium installed, also run
`python3 scripts/test-preview.py` and `python3 scripts/test-interactive.py`.
The interactive suite exercises edits and reload persistence, update staging,
and dashboard/settings layout from 320 to 1440 pixels. It resets demo state.
`test-backend.py` compiles installed ucode, checks JS syntax and stages/reverts a
container-only test UCI interface. `verify-image.py` extracts and checks the
actual firmware; it expects the named local builder container used in development.
Backend/image checks currently use the original Mac's named Docker context.
See [recorded development validation](docs/validation) and the known-issues file
for actual results, including the responsive failure.

Before installation, verify your exact revision, use wired access and have an
alternate internet connection and stock recovery plan. Read the
[hardware test record](docs/validation/archer-c6-us-v3.20.md) for the tested unit
and remaining checks. Do not force an upgrade or assume old configuration can
be imported across swconfig-to-DSA migration.

## Project guides

- [Install readiness](docs/installation.md) and [agent handoff](docs/agent-install.md)
- [Feature and validation matrix](docs/features.md), [known issues](docs/known-issues.md),
  and [mesh limits](docs/mesh.md)
- [Contributing](CONTRIBUTING.md), [automated checks](docs/validation), and
  [update and signing design](docs/updates.md)
- [Separate browser preview](https://foxcornlab.github.io/better-firmware/emulator/)

## Credits and licenses

Cortex is dtechterminal's work; this project adapts it for C6 hardware using
OpenWrt's official profile. Preserve all upstream notices. The repository license
is GPL-2.0; individual upstream components retain their Apache-2.0 and other
licenses. See [NOTICE.md](NOTICE.md). Before publishing binary releases, package
required corresponding sources and notices for the exact firmware components.
