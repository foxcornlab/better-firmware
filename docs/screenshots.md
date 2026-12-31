# Better Firmware screenshots

All preview images use synthetic telemetry and example credentials. They show
the UI running in the local OpenWrt userspace simulator, not a flashed C6.
The screenshot set is source-controlled so reviewers and AI agents can compare
changes. The UI remains adapted from Cortex; the project is Better Firmware.

## Current interface

| Screen | Desktop | Phone |
|---|---|---|
| Dashboard | [Open](screenshots/dashboard-desktop.png) | [Open](screenshots/dashboard-phone.png) |
| Wi-Fi / channel plan | [Open](screenshots/settings-wifi-desktop.png) | [Open](screenshots/settings-wifi-phone.png) |
| PPPoE editor | [Open](screenshots/settings-internet-desktop.png) | — |
| Ad blocking / list selection | [Open](screenshots/settings-cybersecure-desktop.png) | — |
| Experimental 802.11s mesh | [Open](screenshots/settings-mesh-desktop.png) | — |
| GitHub updates / demo staging | [Open](screenshots/settings-updates-desktop.png) | — |

![Better Firmware dashboard](screenshots/dashboard-desktop.png)

![Better Firmware Wi-Fi on a phone](screenshots/settings-wifi-phone.png)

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
