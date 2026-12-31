# Attribution and source

This is an unofficial development adaptation dated 2026-12-31. It is not an
OpenWrt, TP-Link or dtechterminal release and is not endorsed by those projects.
TP-Link branding in the interface identifies the intended hardware.

Cortex comes from [dtechterminal/luci-cortex](https://github.com/dtechterminal/luci-cortex),
commit `87d3c976cd79a0d068c232b141f03d5b40533a49`. The repository's GPL-2.0 license,
component Apache-2.0 notices, Lucide icon license and other attribution remain
applicable. Original source and notices are preserved under `upstream/luci-cortex`.
The theme's detailed attribution is in
`upstream/luci-cortex/packages/luci-theme-cortex/LICENSE`.

All adaptations are expressed in `scripts/prepare_overlay.py`. Changed upstream
source files carry a modification notice, and the generated image includes
`/usr/share/c6-cortex/NOTICE` and component license copies. New port scripts are
provided under GPL-2.0; upstream components retain their respective licenses.

The source archive contains the Cortex source, generated overlay and adaptation
scripts. It does not contain the complete source of every official OpenWrt binary
package. Those binaries are assembled unchanged using the official ImageBuilder;
the package manifest and CycloneDX BOM identify them. This local development
handoff is not a public firmware distribution. Before public redistribution,
prepare corresponding source for all required components and review their notices.

There is no warranty. See the [Archer C6 US v3.20 test record](docs/validation/archer-c6-us-v3.20.md)
for the exact build and hardware test scope.
