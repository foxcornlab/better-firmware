# Beginner and AI-assisted installation guide

**The v0.2.0 candidate was tested on a physical TP-Link Archer C6 US v3.20.**
See the [hardware test record](validation/archer-c6-us-v3.20.md). Other C6
revisions and other routers require their own official profile and validation.
Changing the stock TP-Link page into this UI is not a theme upload to stock:
the interface runs on OpenWrt.

For a guided tour with screenshots, start with the
[illustrated walkthrough](walkthrough.md).

## Find the firmware build

Use the [firmware build and artifact links](../README.md#firmware-builds) to
find the images, checksums and build metadata. Match the exact image to your
router and installation route before flashing.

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
device instructions. A successful install on one US v3.20 unit does not
verify every stock firmware version or the full recovery path.

## Installation is a separate approved stage

For screenshots of the manual upgrade screens and where to cancel a dry run,
see [Manual update from OpenWrt or Better Firmware](walkthrough.md#4-manual-update-from-openwrt-or-better-firmware).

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

### First sign-in and setup

On a clean installation, keep Ethernet connected and open the OpenWrt LAN
address (normally `192.168.1.1`). The standard LuCI sign-in opens the Better
Firmware setup guide on first login. The guide asks you to:

1. Set a new administrator password. This is separate from the ISP and Wi-Fi
   passwords and takes effect immediately.
2. Confirm the router’s country or region and time zone. A single-zone region
   selects its zone automatically; in a multi-zone region the wizard suggests
   your device’s zone if it belongs there, otherwise it asks you to choose.
   This works offline without IP geolocation. When WAN is up, NTP synchronizes
   the clock but does not choose the time zone. Fresh installs use
   [Cloudflare Time](https://developers.cloudflare.com/time-services/ntp/)
   and OpenWrt’s assigned NTP Pool servers; existing NTP settings are kept.
3. Choose automatic IP (DHCP), PPPoE, or keep the existing WAN settings. For
   PPPoE, enter the ISP-supplied login and password. Only enter a WAN MAC override
   if your provider requires it. If your provider or old router specifies a PPPoE
   MTU, enter it; otherwise leave the field blank. MTU does not fix a rejected
   login. For tagged VLANs, static IP, or other advanced WAN settings, use
   **Settings → Internet** after setup.
4. Optionally set the Wi-Fi name and password for the LAN access points. The
   chosen country controls Wi-Fi radio rules. Leave Wi-Fi unchanged to configure
   it later.
5. Review and apply over Ethernet. Do not choose an unchecked apply when
   reconnecting fails. Once settings are saved, open the dashboard to check WAN.

An existing Better Firmware install that already completed setup is not
prompted after an upgrade with config kept. Use **Settings → System → Maintenance
→ Run setup again** if needed. The guide does not change the LAN IP, import a
TP-Link backup, or treat saved settings as a working ISP connection.

After an approved physical install, verify both Wi-Fi bands, WAN/PPPoE,
DHCP/DNS, IPv6 and throughput, and confirm the running firmware version. Enable
one small adblock list first. Mesh and offload need separate compatibility
tests. Record results with exact hardware revision and recovery status, without
exposing credentials.

### Change the router’s DNS

Go to **Settings → Internet → DNS resolver**:

| Profile | What it uses |
| --- | --- |
| **Cloudflare + Google** (fresh-install default) | [Cloudflare `1.1.1.1`](https://developers.cloudflare.com/1.1.1.1/ip-addresses/), then [Google `8.8.8.8`](https://developers.google.com/speed/public-dns/docs/using) if needed |
| **AdGuard DNS** | [AdGuard’s ad- and tracker-filtering servers](https://adguard-dns.io/en/public-dns.html), `94.140.14.14` and `94.140.15.15` |
| **Custom DNS** | Your primary IPv4 or IPv6 address, plus an optional alternate |
| **Automatic** | DNS servers supplied by active network connections; use this if your ISP or VPN needs its own DNS |

Upgrades with settings kept do not override your current DNS. The profile
changes what the router forwards, not how your devices receive their LAN
addresses. Local domain-specific forwarders are preserved. Devices with their
own DNS or Private DNS can bypass it, and these profiles do not enable
encrypted DNS.

For a UI port to another router, the agent must repeat this process using that
router's official OpenWrt profile, RAM/flash constraints, package support and
recovery instructions. Do not reuse the C6 binary.
