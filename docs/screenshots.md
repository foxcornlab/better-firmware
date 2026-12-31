# Better Firmware screenshots

These reference screenshots show the Better Firmware interface with example
data. They were not captured from a physical Archer C6 and do not establish
hardware compatibility. See [Firmware builds](../README.md#firmware-builds)
for firmware artifacts and validation status.

## Current interface

The light and dark modes were selected in the real LuCI/Cortex UI. Desktop
captures use a 1440px viewport; phone captures use 390px. The [public emulator](https://foxcornlab.github.io/better-firmware/emulator/) runs
the actual interface with browser-local sample settings.

| Screen | Light desktop | Dark desktop | Light phone | Dark phone |
| --- | --- | --- | --- | --- |
| Dashboard | [Open](screenshots/current/dashboard-light-desktop.png) | [Open](screenshots/current/dashboard-dark-desktop.png) | [Open](screenshots/current/dashboard-light-phone.png) | [Open](screenshots/current/dashboard-dark-phone.png) |
| Wi-Fi / channel plan | [Open](screenshots/current/wifi-light-desktop.png) | [Open](screenshots/current/wifi-dark-desktop.png) | [Open](screenshots/current/wifi-light-phone.png) | [Open](screenshots/current/wifi-dark-phone.png) |
| Region and time setup (local simulator) | [Open](screenshots/current/setup-location-light-desktop.png) | – | – | [Open](screenshots/current/setup-location-dark-phone.png) |
| First-run internet setup (local simulator) | [Open](screenshots/current/setup-light-desktop.png) | – | – | [Open](screenshots/current/setup-dark-phone.png) |
| Setup review and buttons (local simulator) | [Open](screenshots/current/setup-review-light-desktop.png) | – | – | [Open](screenshots/current/setup-review-dark-phone.png) |
| Internet | [Open](screenshots/current/internet-light-desktop.png) | [Open](screenshots/current/internet-dark-desktop.png) | – | – |
| DNS resolver (local simulator) | [Open](screenshots/current/dns-light-desktop.png) | – | – | [Open](screenshots/current/dns-dark-phone.png) |
| Ad blocking | [Open](screenshots/current/cybersecure-light-desktop.png) | [Open](screenshots/current/cybersecure-dark-desktop.png) | – | – |
| Experimental mesh | [Open](screenshots/current/mesh-light-desktop.png) | [Open](screenshots/current/mesh-dark-desktop.png) | [Open](screenshots/current/mesh-light-phone.png) | [Open](screenshots/current/mesh-dark-phone.png) |
| Firmware updates | [Open](screenshots/current/updates-light-desktop.png) | [Open](screenshots/current/updates-dark-desktop.png) | – | – |

### Desktop · light

![Dashboard in light mode](screenshots/current/dashboard-light-desktop.png)

![Wi-Fi settings in light mode](screenshots/current/wifi-light-desktop.png)

### Phone · light

<img src="screenshots/current/dashboard-light-phone.png" alt="Mobile dashboard in light mode" width="290"> <img src="screenshots/current/wifi-light-phone.png" alt="Mobile Wi-Fi settings in light mode" width="290">

### Desktop · dark

![Dashboard in dark mode](screenshots/current/dashboard-dark-desktop.png)

The previous gallery images remain in `screenshots/` for existing links.

## Original reports

The owner supplied these examples of clipping. They are preserved for comparison:

- [Dashboard chart/table clipping](screenshots/reported/dashboard-clipping.png)
- [Channel-plan clipping](screenshots/reported/channel-plan-clipping.png)

## Earlier captures and diagnostics

The [archive directory](screenshots/archive) contains the earlier light/dark,
desktop/phone, Wi-Fi, Internet, adblock and mesh captures, including screenshots
before the Better Firmware name was selected. Those historical images may say
Cortex or show older controls. It also includes the 1024px overflow diagnostic.
Do not mistake historical screenshots for proof that current issues are fixed.

See [known issues](known-issues.md) for the incomplete responsive test result and
the work deferred to the next phase.
