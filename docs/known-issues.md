# Known issues and next phase

The current phase publishes the independent Better Firmware source repository,
documentation, preview and development build process. The landing page and
further improvements are deferred at the owner's request.

## Confirmed or open issues

- The last full interactive browser run passed Wi-Fi and PPPoE edits/passwords,
  adblock/list Apply/reload, simulated mesh configuration, update-stage/cancel
  and responsive page checks at 320, 375, 390 and 768px. It **failed** on the
  1024px dashboard: the page extended to about 1078px, primarily from the active
  channel widget. Therefore the complete responsive suite is not green.
- Chart tables now have contained scroll regions and wrap in narrow cards.
  Channel plans scroll within each band. More usability review is needed for
  discoverability of off-screen columns/channels and fixed mobile chrome.
- A newly enabled mesh interface appears with `?` as its Wi-Fi table name;
  the dedicated Mesh settings retain the configured mesh ID. Improve the shared
  Wi-Fi row label in the next phase.
- The simulator has one shared local state. It does not model PPPoE authentication,
  DNS filtering, Wi-Fi disconnect/reconnect, mesh peers, a kernel or a bootloader.
  Simulated Apply succeeds without real connectivity rollback. Test values only.
- The mesh capability probe detects a mesh mode in `iw phy` output, not every
  selected-radio/AP/mesh combination. Actual PHY and peer validation is open.
- OTA installation, signing keys/verification, complete release-source packaging
  and hardware upgrade/recovery tests are not complete. GitHub discovery and
  simulated staging are available; no ready OTA release is published.
- There are no physical boot, port-map, radio, ISP, performance, memory or recovery
  results yet. Exact stock US v3.20 acceptance remains open.
- Some developer helper commands still default to the original named Mac Docker
  context. Main simulator startup can use `C6_DOCKER_CONTEXT=default` on Linux.

## Next-phase order

1. Fix the remaining 1024px channel-widget overflow and mesh row name, strengthen
   tests, and rerun the complete interaction/responsive matrix in both themes.
2. Review beginner/contributor onboarding from a clean clone on Linux and macOS.
3. Complete the signed release/staging implementation and its failure tests using
   the update design; keep installation gated until hardware recovery is proven.
4. Obtain wired access and a spare/recoverable test router; validate the actual
   US revision, mesh peers, memory and updates with recorded evidence.
5. Build the requested landing page after the supported/experimental statuses and
   screenshots are stable. Do not advertise untested hardware as ready.
