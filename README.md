![Better Firmware for Archer C6 V3, with a rendered black four-antenna router](docs/assets/cover.webp)

# Better Firmware

An OpenWrt build for the TP-Link Archer C6 V3 with a Cortex dashboard.
Set up your connection, see what’s on your network, and manage Wi‑Fi without
digging through menus. Standard LuCI is still there for advanced settings.

[![Try the Web Simulator](docs/assets/button-simulator.svg)](https://foxcornlab.github.io/better-firmware/emulator/)
[![Get Firmware](docs/assets/button-firmware.svg)](#firmware-builds)
[![Setup Guide](docs/assets/button-guide.svg)](docs/walkthrough.md)

## A look at the interface

| Light dashboard | Dark Wi-Fi settings |
| :--- | :--- |
| <a href="docs/screenshots/current/dashboard-light-desktop.png"><img src="docs/screenshots/current/dashboard-light-desktop.png" width="320" alt="Light dashboard with network overview"></a> | <a href="docs/screenshots/current/wifi-dark-desktop.png"><img src="docs/screenshots/current/wifi-dark-desktop.png" width="320" alt="Dark Wi-Fi settings"></a> |

[![View the full screenshot gallery](docs/assets/button-gallery.svg)](docs/gallery.md)

The simulator and screenshots use sample data. Try it on [GitHub Pages](https://foxcornlab.github.io/better-firmware/emulator/) or the [Cloudflare mirror](https://better-firmware-preview.pages.dev/emulator/). Don’t enter real ISP credentials.

## Firmware builds

**Hardware-tested:** v0.2.0 ran on an Archer C6 **US v3.20**. The v0.2.1
image passed the on-device compatibility check, but was not flashed.
Both use OpenWrt 25.12.7. **Signed OTA is not live.**

| I want to… | Start here |
| --- | --- |
| **Install from TP-Link firmware** | Download the **factory** `.bin` from [Releases](https://github.com/foxcornlab/better-firmware/releases) when available. Follow the [illustrated stock install](docs/walkthrough.md#2-first-install-from-tp-link-firmware). |
| **Update Better Firmware** | Go to [Settings → Updates](docs/walkthrough.md#5-signed-ota) on the router once signed OTA goes live. No manual download for a supported OTA update. |
| **Return to TP-Link stock** | Follow the [illustrated wired recovery guide](docs/stock-recovery.md). |
| **Report a bug** | [Open a GitHub issue](https://github.com/foxcornlab/better-firmware/issues/new?template=bug.md) with your firmware version and what you saw. Leave out passwords and backups. |

**Release status:** The public firmware downloads and first signed OTA are not live yet. [Actions builds](https://github.com/foxcornlab/better-firmware/actions/workflows/build.yml) are temporary review artifacts, not public releases.

## RAM and storage

On the tested Archer C6 US v3.20, LuCI showed **30.03 MiB RAM available**
and **352 KiB used of 5.63 MiB writable flash**.
[See the resource readings](docs/benchmarks.md).

## More detail

- [Compatibility and recovery](docs/installation.md) · [Ask a coding agent for a compatibility check](docs/agent-install.md#ask-an-agent-to-help)
- [Features and limits](docs/features.md) · [Signed OTA](docs/updates.md) · [Known issues](docs/known-issues.md)
- [Build from source](docs/build.md) · [Contribute](CONTRIBUTING.md) · [Validation history](docs/validation/)

Built on [OpenWrt](https://openwrt.org/) and [dtechterminal’s Cortex](https://github.com/dtechterminal/luci-cortex).
Unofficial, not endorsed by TP-Link. See [licenses and attribution](NOTICE.md).
