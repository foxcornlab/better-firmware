# Better Firmware for TP-Link Archer C6 V3

An unofficial development port of [dtechterminal's Cortex UI](https://github.com/dtechterminal/luci-cortex)
to the official OpenWrt Archer C6 V3 hardware profile. **Development firmware only.
It has not been boot-tested on a physical Archer C6.**

Base: OpenWrt **25.12.7**, `ramips/mt7621`, `tplink_archer-c6-v3`, kernel 6.12.122.
The initial intended device is Archer C6 US v3.20. Stock firmware acceptance and
recovery on that exact revision remain untested. This is not a TP-Link release.

| Start here | What you get |
| --- | --- |
| [Launch the browser emulator](https://foxcornlab.github.io/better-firmware/emulator/) ([Cloudflare mirror](https://better-firmware-preview.pages.dev/emulator/)) | Use the actual LuCI/Cortex UI with synthetic router data and browser-local settings |
| [Get a development build](#firmware-builds) | Factory and sysupgrade artifacts, package manifests, and checksums |
| [Run the agent compatibility check](#ask-an-agent-to-help) | A copyable prompt for an install readiness report, not an automatic flash |
| [Read the project guides](#project-guides) | Hardware limits, contributor instructions, and release status |

## Interface preview

**[Launch the emulator](https://foxcornlab.github.io/better-firmware/emulator/)** to try
Wi-Fi and PPPoE edits, ad-block lists, mesh settings, and mock update staging.
Use test values only. Apply and reload behave like the UI on a router, but all
edits stay in this browser. Reset clears the sample settings. The site doesn't
run an OpenWrt kernel, connect to a router, or flash firmware.

The dashboard and settings below are captured from the Better Firmware UI with
example data. They do not show a physically tested router.

[![Better Firmware dashboard in light mode](docs/screenshots/current/dashboard-light-desktop.png)](https://foxcornlab.github.io/better-firmware/emulator/)

| Wi-Fi · light | Internet · light |
| --- | --- |
| [![Wi-Fi channels and radios in light mode](docs/screenshots/current/wifi-light-desktop.png)](docs/screenshots/current/wifi-light-desktop.png) | [![Internet settings in light mode](docs/screenshots/current/internet-light-desktop.png)](docs/screenshots/current/internet-light-desktop.png) |

[Open the full screenshot gallery](docs/screenshots.md) for phone screenshots,
ad blocking, mesh, update settings, and the dark-theme comparison. There is
also a [static screenshot gallery](https://foxcornlab.github.io/better-firmware/)
if your browser does not support the emulator.

**First-run setup:** [light desktop](docs/screenshots/current/setup-light-desktop.png) ·
[dark phone](docs/screenshots/current/setup-dark-phone.png) ·
[setup guide](docs/installation.md#first-sign-in-and-setup). These captures use
dummy values in the local simulator; the public emulator opens to the dashboard.

## Firmware builds

**There is no hardware-validated release.** For development review, open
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

Before a physical installation, obtain a USB-C Ethernet adapter, test wired
access and a backup internet connection, preserve stock settings/credentials,
and establish the exact stock recovery procedure. The official C6 metadata
warns about swconfig-to-DSA configuration migration. Do not force an upgrade or
assume an old configuration can be imported. Physical Wi-Fi country settings
must match the actual location, rather than the US label alone.

Remaining checks include boot/recovery, port mapping, both radios, real PPPoE,
IPv6, mesh interoperability between OpenWrt peers, adblock memory use and sustained
load. Report exact hardware revisions and distinguish build-only from boot-tested.

## Project guides

- [Install readiness](docs/installation.md) and [agent handoff](docs/agent-install.md)
- [Feature and validation matrix](docs/features.md), [known issues](docs/known-issues.md),
  and [mesh limits](docs/mesh.md)
- [Contributing](CONTRIBUTING.md), [automated checks](docs/validation), and
  [update and signing design](docs/updates.md)
- [Browser preview branch](https://github.com/foxcornlab/better-firmware/tree/web-preview)

## Credits and licenses

Cortex is dtechterminal's work; this project adapts it for C6 hardware using
OpenWrt's official profile. Preserve all upstream notices. The repository license
is GPL-2.0; individual upstream components retain their Apache-2.0 and other
licenses. See [NOTICE.md](NOTICE.md). Before publishing binary releases, package
required corresponding sources and notices for the exact firmware components.
