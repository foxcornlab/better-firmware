# Better Firmware browser preview

Public preview of the Archer C6 V3 interface with example data. The six screens
come from the local LuCI test environment. This site is a static walkthrough,
with a browser-only Wi-Fi save exercise. It is not the Docker/LuCI test server
and it cannot connect to or configure hardware.

The firmware and contributor-only test runtime live on [main](https://github.com/foxcornlab/better-firmware/tree/main).
This branch itself is the root source for GitHub Pages and for the Cloudflare
Pages deployment. The following command uploads only static website files:

```sh
output=$(mktemp -d)
cp index.html style.css app.js "$output/"
cp -R assets "$output/"
wrangler pages deploy "$output" --project-name better-firmware-preview --branch web-preview --commit-hash "$(git rev-parse HEAD)"
```
