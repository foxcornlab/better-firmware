# Better Firmware for TP-Link Archer C6 V3

An unofficial development port of [dtechterminal's Cortex UI](https://github.com/dtechterminal/luci-cortex)
to the official OpenWrt Archer C6 V3 hardware profile. **No physical C6 validation
has been performed. Nothing in the simulator flashes or configures a router.**

Base: OpenWrt **25.12.7**, `ramips/mt7621`, `tplink_archer-c6-v3`, kernel 6.12.122.
The initial intended device is Archer C6 US v3.20. Stock firmware acceptance and
recovery on that exact revision remain untested. This is not a TP-Link release.

- [Screenshots and reported layout problems](docs/screenshots.md)
- [Available, experimental and missing features](docs/features.md)
- [Beginner installation guide](docs/installation.md)
- [AI-agent instructions](AGENTS.md)
- [Known issues and next phase](docs/known-issues.md)
- [GitHub update and release plan](docs/updates.md)

![Better Firmware dashboard](docs/screenshots/dashboard-desktop.png)

## Try the interactive simulator

It runs the actual Cortex/LuCI interface in a disposable OpenWrt x86 userspace
container, with simulated radio/network telemetry. Wi-Fi, PPPoE, blocklist and
mesh edits save to an isolated JSON store. Save for Later stages changes; Apply
commits them to simulator state. Reset simulator restores the example settings.
The proxy never forwards configuration mutations to the container or a router.

Use **test credentials only**. Settings survive page reloads and proxy restarts
in `.local/simulator-state.json`, which is ignored by git. There is one shared
local simulation state, not separate per-user accounts. Never expose this tool
on a public interface. Login to the disposable preview as `root`, empty password.

Requirements: Docker, Python 3, git and bash. On Apple Silicon, the supplied
Colima setup uses Apple Virtualization/Rosetta. Other Docker installations need
Linux amd64 image emulation where applicable.

```sh
git clone https://github.com/foxcornlab/better-firmware.git
cd better-firmware
# Mac with Colima:
bash scripts/start-preview.sh
# Linux / an existing ordinary Docker context:
C6_DOCKER_CONTEXT=default bash scripts/start-preview.sh
```

Open http://127.0.0.1:8089/cgi-bin/luci/admin/dashboard and keep the proxy running.
First provisioning downloads official OpenWrt packages. On the original Mac,
work lives at `/Users/foxcorn/Documents/clip/c6-cortex`; the project uses the
explicit `colima-c6-cortex` context and does not replace the default context.
Stop that VM with `colima stop c6-cortex` after review.

The simulator has no real Wi-Fi radios, PPPoE authentication, mesh peers, DNS
filtering or update installation. An Active adblock status represents the chosen
simulation configuration; it does not filter this computer's traffic. Changing
an SSID does not change the network your browser is connected to.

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
- GitHub release discovery plus a simulated update-staging exercise.
  **OTA installation is not enabled.** See [the complete update plan](docs/updates.md)
  for signing, image checks, configuration compatibility, source packaging,
  release approval, installation and recovery gates.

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

## Credits and licenses

Cortex is dtechterminal's work; this project adapts it for C6 hardware using
OpenWrt's official profile. Preserve all upstream notices. The repository license
is GPL-2.0; individual upstream components retain their Apache-2.0 and other
licenses. See [NOTICE.md](NOTICE.md). Before publishing binary releases, package
required corresponding sources and notices for the exact firmware components.
