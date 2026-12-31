# Feature and validation matrix

All entries refer to the Archer C6 V3 development port. No real-router feature
has been physically validated by this project yet. “Included” means packaged
code/UI, not a measured hardware result.

| Feature | Included / available | Validation and limitations |
|---|---|---|
| Better Firmware interface | Adapted Cortex theme, TP-Link identification | Actual LuCI views; some layout issues remain |
| First-run setup guide | Administrator, region/time zone, DHCP/PPPoE, optional WAN MAC, Wi-Fi, review | Dummy settings and checked apply exercised in the local Mac simulator; physical first boot and ISP login still unverified |
| Dashboard / topology / clients / ports | Included | Synthetic clients, traffic, uptime and port state |
| Light and dark appearance | Included | Captured and reviewed; mid-width issue recorded |
| Mobile interface | Inherited responsive UI + clipping fixes | 320–768px checks passed in the recorded run; full suite not green |
| Wi-Fi name and password | Cortex editor included | Edit, Apply and reload persistence tested |
| Radio/channel/channel plan | Included | Synthetic channel capabilities; does not change a radio |
| 2.4 / 5 GHz | Official C6 profile | Both radios still need physical tests |
| 6 GHz | Not supported by this C6 | Disabled upstream UI affordance is not a capability |
| PPPoE username/password/MTU | Cortex editor + official PPPoE package | Edit, Apply and reload tested; no ISP authentication |
| DNS profiles | Cloudflare + Google default; AdGuard, Custom and Automatic | dnsmasq primary/fallback tested offline; settings apply tested in the local simulator |
| DHCP / static WAN | Included | Configuration UI; no real upstream link |
| VLANs / LAN / DHCP / firewall | Generic OpenWrt controls | No physical packet forwarding test |
| IPv6 | Official OpenWrt base + UI | Excitel prefix/delegation behaviour untested |
| Software/hardware flow offload | Generic firewall4 options | Throughput and interaction with accounting/SQM untested |
| WireGuard | Official tools/module/UI | No live tunnel test |
| Ad blocking | adblock-fast + editable list switches | Enable/list selection/Apply/reload tested; Active is simulated |
| Per-client traffic | nlbwmon | Synthetic sample traffic |
| History / statistics | collectd + RRD in RAM | Sample history; RAM restarts after reboot |
| Mesh backhaul | Experimental 802.11s + SAE UI and wpad variant | Config Apply tested; no mesh peers/radio link |
| OneMesh / EasyMesh / Deco | Not implemented | No compatibility promise with stock TP-Link satellites |
| Fast roaming / central mesh management | Not added | 802.11s backhaul alone does not provide these |
| GitHub release discovery | Automatic stable-tag discovery | Tag discovery is not signature verification |
| Signed GitHub OTA | Signed staging and user-approved install path | Installation locked until exact-hardware recovery verification; not hardware-tested |
| Standard LuCI backup/flash page | Retained | No physical flash performed |
| Nokia VoIP / GPON / IPTV provisioning | Removed | No matching C6 hardware/services |
| Nokia dual-slot rollback | Not included | Must establish the C6's wired recovery path |
| TR-069 / NAS UI | Removed | No matching services packaged |
| Snort / Tailscale / AmneziaWG | Not packaged | Excluded to keep the build focused/light |
| Channel AI / accelerated speed test / multi-WAN backend | Not packaged | Unavailable state handled; no false service claim |

See [known issues](known-issues.md), [mesh details](mesh.md),
[installation boundaries](installation.md) and [the update plan](updates.md).
