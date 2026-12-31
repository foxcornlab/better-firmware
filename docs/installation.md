# Beginner and AI-assisted installation guide

**This is a development project, not a ready-to-flash recommendation.** Its
intended router is TP-Link Archer C6 V3, initially the US v3.20 unit. Other C6
revisions and other routers require their own official profile and validation.
Changing the stock TP-Link page into this UI is not a theme upload to stock:
the interface runs on OpenWrt.

## Find the firmware build

Use the [firmware build and artifact links](../README.md#firmware-builds) to
find the development images, checksums and build metadata. There is no
hardware-validated release for the US v3.20 unit. Do not flash solely because
a build is available.

For AI-assisted work, start with [the project rules](../AGENTS.md), the
[feature matrix](features.md) and [known issues](known-issues.md). Ask for the
exact image, supporting checks and unresolved device risks before any install.

## Prepare before discussing a physical flash

1. Read the underside label and current stock firmware version. Record model,
   hardware revision and region without posting serials, MACs or credentials.
2. Verify the exact installation and recovery route using the official device
   page: https://openwrt.org/toh/tp-link/archer_c6_v3 . If it cannot be read or
   does not cover your exact stock situation, resolve that gap before proceeding.
3. Use Ethernet from a computer. A Mac without a port needs a working USB-C
   Ethernet adapter. OpenWrt Wi-Fi may initially be disabled. Do not rely on
   the Wi-Fi connection being flashed as your only management path. A mobile
   hotspot is only an internet fallback; it does not provide wired access to
   the router. Before proceeding, turn the computer’s Wi-Fi off and verify
   that the stock router management page still loads over the LAN cable.
4. Download a stock backup and record settings separately: PPPoE username/key,
   WAN VLAN, MTU, MAC binding if required, DNS, LAN address/DHCP, SSIDs and IPv6.
   Keep backups private and outside the repository. Stock binary backups cannot
   be imported as OpenWrt configuration. Obtain missing credentials from the ISP.
5. Establish whether an external ONU is bridged or routing and which device
   performs PPPoE. Preserve the ONU configuration; this C6 port has no GPON UI.
6. Prepare a tested mobile hotspot/alternate connection, the exact vendor stock
   recovery firmware and the verified recovery procedure for this revision.
7. Choose an exact reviewed build and check board/version/compatibility metadata,
   file size and SHA-256. Do not assume a GitHub upload or a passing source check
   establishes authenticity, hardware safety or stock acceptance.

## Which file format applies?

| Current system | Candidate file | Required condition |
|---|---|---|
| Verified compatible stock initial-install route | `openwrt-25.12.7-better-firmware-dev-ramips-mt7621-tplink_archer-c6-v3-squashfs-factory.bin` | Exact stock route and US revision acceptance verified first |
| Already running compatible OpenWrt | Matching `...-squashfs-sysupgrade.bin` | Correct board/layout, preflight passed, configuration compatibility reviewed |
| Different C6 revision / another model | Neither | Build and validate that model's official profile separately |

The final filenames and hashes are recorded by the actual build's `profiles.json`
and `sha256sums`; future versions will change the prefix. Extract the development
artifact archive before inspecting it. Never upload the zip/tar archive itself
to the router's firmware field. Example checksum verification after extraction:

```sh
shasum -a 256 -c sha256sums
```

This guide intentionally does not invent a stock recovery filename/IP/button
sequence or provide a force-flash command. Those must come from verified exact
device instructions. The stock US v3.20 installation route remains untested here.

## Installation is a separate approved stage

Have the agent show the exact image, hash, method, backup and recovery plan.
Approve that specific operation only when the prerequisites are met. Follow the
verified stock instructions for an initial install; use standard OpenWrt LuCI
backup/flash tools for an already compatible OpenWrt system. Do not force a
rejected image. Never use Nokia firmware, a bootloader image or a raw partition
write. Do not disconnect power or Ethernet during an approved flash.

The official C6 image warns about swconfig-to-DSA configuration migration. Do
not retain incompatible old configuration or override the warning. A clean
configuration/reconfiguration may be necessary; this project has not tested
migration. Custom UI files must be included in every later image or a standard
OpenWrt upgrade may replace them.

After an approved physical install, set an administrator password through a
trusted local connection, configure the correct local regulatory country, LAN
and WAN/PPPoE details, and test both bands, DHCP/DNS, IPv6 and throughput. Enable
one small adblock list first. Mesh and offload need separate compatibility tests.
Confirm the running version and real connectivity; an upload/reboot alone does
not prove success. Record results with the exact hardware revision and recovery
test status, without exposing credentials.

For a UI port to another router, the agent must repeat this process using that
router's official OpenWrt profile, RAM/flash constraints, package support and
recovery instructions. Do not reuse the C6 binary.
