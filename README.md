# Better Firmware browser emulator and gallery

[GitHub Pages](https://foxcornlab.github.io/better-firmware/emulator/) ·
[Cloudflare Pages](https://better-firmware-preview.pages.dev/emulator/)

This branch serves the actual Better Firmware LuCI/Cortex interface with a
browser-local substitute for router RPCs. The renderer, form controls, dialogs,
Apply workflow, and theme controls are the same client code used by the real UI.
The public emulator is not a full OpenWrt virtual machine and does not run kernel,
radio, PPPoE, firewall, or firmware-install operations. The screen picker lists
the supported views. Hardware-only shortcuts keep the demo open and explain
why they are unavailable.

Settings are saved in IndexedDB for each browser profile. The worker recognizes
a fixed set of sample-data operations and never proxies a visitor's requests to
a server or network device. Use test values only, and select **Reset sample
settings** to clear the local fixture. Modern browsers require HTTPS (or
localhost) for the service worker. If an in-app or private browser blocks it,
use the launcher’s retry or screenshot gallery link.

Firmware and the Docker-based development test runtime live on
[main](https://github.com/foxcornlab/better-firmware/tree/main). The captured
templates and fixture data are sourced exclusively from the synthetic local
container. Never export from a physical router or expose the local Python proxy
publicly. See [upstream notices](emulator/licenses/SOURCES.md).

## Local and hosted testing

From this branch, run `python3 -m http.server 8091 --bind 127.0.0.1` and open
`http://127.0.0.1:8091/emulator/`. With Playwright/Chromium installed, run
`python3 tools/test-emulator.py http://127.0.0.1:8091/`. Run
`python3 tools/test-startup.py` for cold-link and recovery tests in Chromium
and WebKit.

The GitHub Pages source is this branch root. To update the direct Cloudflare
Pages deployment, build from this branch:

```sh
sh build.sh
npx --yes wrangler@4.50.0 pages deploy dist --project-name better-firmware-preview --branch web-preview --commit-hash "$(git rev-parse HEAD)"
```
