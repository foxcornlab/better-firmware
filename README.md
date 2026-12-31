![Better Firmware for Archer C6 V3, with a rendered black four-antenna router](docs/assets/cover.webp)

# Better Firmware

An OpenWrt build for the TP-Link Archer C6 V3 with a Cortex dashboard.
Set up your connection, see what’s on your network, and manage Wi‑Fi without
digging through menus. Standard LuCI is still there for advanced settings.

[![Try the Web Simulator](docs/assets/button-simulator.svg)](https://foxcornlab.github.io/better-firmware/emulator/)
[![Get Firmware](docs/assets/button-firmware.svg)](#firmware-builds)
[![Setup Guide](docs/assets/button-guide.svg)](docs/walkthrough.md)

## Try it before you flash

The [web simulator](https://foxcornlab.github.io/better-firmware/emulator/) uses
sample data. You can explore the dashboard and try the settings without touching
your router. Don’t enter real ISP credentials. If GitHub Pages doesn’t load,
use the [Cloudflare mirror](https://better-firmware-preview.pages.dev/emulator/).

## Firmware builds

**Hardware-tested:** v0.2.0 ran on an Archer C6 **US v3.20**. The v0.2.1
image passed the on-device compatibility check, but was not flashed.
Both use OpenWrt 25.12.7. **Signed OTA is not live.**

- [GitHub Releases](https://github.com/foxcornlab/better-firmware/releases) lists public releases when available.
- [Builds on GitHub Actions](https://github.com/foxcornlab/better-firmware/actions/workflows/build.yml) has review artifacts from successful runs. These require sign-in and expire after 14 days.
- [The illustrated walkthrough](docs/walkthrough.md) shows which file to choose, how to back up, and where to stop for a no-flash check. Use **factory** only for a verified stock installation route. Use **sysupgrade** for an already compatible OpenWrt installation.

## What we measured

[![Wired LAN baseline: 120 of 120 replies, 1 ms p95 at Windows timer resolution, and a 100 Mbps negotiated link](docs/assets/lan-baseline.svg)](docs/benchmarks.md)

On the physical US v3.20 unit running v0.2.0, all 120 wired pings came back.
This is router response time, not Internet speed or sustained throughput.
[See the numbers and how to reproduce them](docs/benchmarks.md).

## More detail

- [Compatibility and recovery](docs/installation.md) · [Ask a coding agent for a compatibility check](docs/agent-install.md#ask-an-agent-to-help)
- [Features and limits](docs/features.md) · [Signed OTA](docs/updates.md) · [Known issues](docs/known-issues.md)
- [Build from source](docs/build.md) · [Contribute](CONTRIBUTING.md) · [Validation history](docs/validation/)

Built on [OpenWrt](https://openwrt.org/) and [dtechterminal’s Cortex](https://github.com/dtechterminal/luci-cortex).
Unofficial, not endorsed by TP-Link. See [licenses and attribution](NOTICE.md).
