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

- [GitHub Releases](https://github.com/foxcornlab/better-firmware/releases) lists public releases when available.
- [Builds on GitHub Actions](https://github.com/foxcornlab/better-firmware/actions/workflows/build.yml) has review artifacts from successful runs. These require sign-in and expire after 14 days.
- [The illustrated walkthrough](docs/walkthrough.md) shows which file to choose, how to back up, and where to stop for a no-flash check. Use **factory** only for a verified stock installation route. Use **sysupgrade** for an already compatible OpenWrt installation.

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
