# Better Firmware: install, set up, and update

For the TP-Link Archer C6 V3 profile (`tplink_archer-c6-v3`). The
[v0.2.0 hardware test](validation/archer-c6-us-v3.20.md) was on one **US v3.20**
unit. A draft for a later version is not a public or signed OTA release.
Screenshots illustrate the interface with sample data; they are not test results.

[Before you start](#1-before-you-start) ·
[First install](#2-first-install-from-tp-link-firmware) ·
[First-run setup](#3-first-run-setup) ·
[Manual update](#4-manual-update-from-openwrt-or-better-firmware) ·
[Signed OTA](#5-signed-ota) ·
[Troubleshooting](#6-aftercare-and-troubleshooting)

## 1. Before you start

1. Read the model, hardware revision and region on the underside label. Record
   the running firmware version. Do not assume another C6 revision or Archer A6
   can use these files. Check the [OpenWrt Archer C6 V3 device page](https://openwrt.org/toh/tp-link/archer_c6_v3).
2. Wire a computer to a **LAN** port and confirm you can open the router's admin
   page over Ethernet. Keep a separate internet connection available. A phone
   hotspot can keep your computer online, but does not give the router internet.
3. Save a configuration backup privately. Record your ISP connection type,
   PPPoE credentials (if applicable), any required WAN VLAN, MTU or MAC override,
   and Wi-Fi details. A TP-Link backup is not an OpenWrt backup.
4. Have the exact stock recovery image and a verified wired recovery procedure
   ready before flashing. Seeing a recovery page is not the same as successfully
   recovering. If you don't have a recovery route, stop at the no-flash check.
5. Download the reviewed image and its matching checksums from
   [GitHub Releases](https://github.com/foxcornlab/better-firmware/releases)
   or the maintainer's authorized review link. Compare SHA-256 before uploading.
   On Windows use `Get-FileHash -Algorithm SHA256 .\filename.bin`; on macOS
   use `shasum -a 256 filename.bin`. Replace `filename.bin` with the actual
   filename. Never upload the entire ZIP, an image from a different build, or
   a firmware image from an unverified mirror.

| What is running now? | Which file? |
| --- | --- |
| TP-Link stock on a verified compatible installation route | `…-squashfs-factory.bin` |
| Compatible OpenWrt or Better Firmware on the same board | `…-squashfs-sysupgrade.bin` |
| Wrong board, region unclear, or image rejected | Stop; never force it |

## 2. First install from TP-Link firmware

The [OpenWrt device support commit](https://lists.infradead.org/pipermail/lede-commits/2021-June/010910.html)
documents the stock web update path for compatible Archer C6 V3 units. Confirm
it applies to your exact stock firmware and region before following it.

1. While wired, sign in to the stock TP-Link interface and make the backup
   from its backup/restore screen.
2. Open **Advanced → System Tools → Firmware Update** on stock versions that
   use that layout. Choose the verified **factory** image. Check the filename
   and follow the stock upgrade confirmation only if the recovery plan is ready.
3. Keep Ethernet and power connected throughout the write and reboot. If the
   stock UI rejects the image, stop rather than altering it or using a force option.
4. Once the router has finished rebooting, reconnect over Ethernet. Renew your
   computer's address if necessary and open the OpenWrt LAN address, normally
   `http://192.168.1.1` on a fresh configuration. Keep the PC on automatic
   addressing unless your device-specific instructions require otherwise.

## 3. First-run setup

1. **Administrator:** Set a new router password. It is distinct from both the
   ISP password and the Wi-Fi password.
2. **Region and time:** Select where the router is physically used. Confirm the
   suggested time zone or choose your own. The zone is chosen offline; network
   time synchronization starts after the router has internet.

   ![Country and time zone in the first-run wizard](screenshots/current/setup-location-light-desktop.png)

3. **Internet:** Choose **Automatic IP (DHCP)** if your upstream assigns an IP
   automatically, or **PPPoE** if the ISP gave you a PPPoE login. Enter those
   credentials on the router only. Leave the WAN MAC and optional MTU blank
   unless your ISP or existing working setup requires them. v0.2.1 adds the
   optional MTU field to the wizard; older versions have it in the WAN editor.
   Use **Settings → Internet** after setup if you need an ISP VLAN or static IP.

   ![Internet connection type in the first-run wizard](screenshots/current/setup-light-desktop.png)

4. **Wi-Fi:** Choose a network name and a strong password. If you leave Wi-Fi
   unchanged, stay on Ethernet and configure it later in **Settings → WiFi**.
5. **Review and apply:** Check the summary, choose **Apply and finish**, and
   use checked apply if prompted. Do not choose an unchecked apply to bypass
   a reconnect failure.

   ![Review and apply in the first-run wizard](screenshots/current/setup-review-light-desktop.png)

6. **Confirm it works:** Open the dashboard. Check firmware version, wired
   login, WAN address, DNS resolution and actual Internet browsing. Join
   each enabled Wi-Fi band from a client and repeat the browsing check.

   ![Better Firmware dashboard with example data and the version badge](screenshots/current/dashboard-light-desktop.png)

## 4. Manual update from OpenWrt or Better Firmware

1. Connect over Ethernet. Open **Advanced (LuCI) → System → Backup / Flash
   Firmware → Generate archive** and save a fresh backup privately.

   ![LuCI Backup / Flash Firmware page with Generate archive and Flash image buttons](screenshots/current/manual-update-luci.png)

2. Download the exact **sysupgrade** image for your board, and match the
   checksum from that same build.
3. Back on **Backup / Flash Firmware**, select **Flash image… → Browse…**,
   choose the `…-sysupgrade.bin`, then select **Upload**. The file goes to
   the router over your local network. This does **not** start flashing.

   ![LuCI upload dialog with the selected sysupgrade filename and Upload button](screenshots/current/manual-update-upload.png)

   LuCI validates the uploaded file and displays its SHA-256. Check it against
   the release checksum. **For a dry run, click Cancel, not Continue.**
   Continue starts the real flash. The screenshots show a local reproduction
   of the LuCI screens, not a flash in progress.

   ![LuCI preflight confirmation with SHA-256 and separate Cancel and Continue buttons](screenshots/current/manual-update-preflight.png)
4. For an actual upgrade, check recovery readiness, the image hash and
   configuration compatibility first. Retain settings only for a supported
   migration; never override a swconfig-to-DSA or image compatibility warning.
   If LuCI asks to force the image, cancel.
5. When ready for the actual upgrade, confirm it and keep power and Ethernet
   connected until reboot completes. Return over Ethernet, confirm the new
   version, and repeat the WAN, DNS and Wi-Fi checks in step 6 above. A successful
   upload or reboot by itself is not a connectivity test.

## 5. Signed OTA

For supported updates after installation, use the router’s Updates screen;
there is no new file to download on your computer. Signed OTA is not live yet.

![Firmware Updates page with the check-and-stage action](screenshots/current/updates-light-desktop.png)

1. Under **Settings → Updates**, select **Check and stage GitHub update**.
   Staging does not reboot or write the flash.
2. The router needs a working WAN connection, correct clock and a newer,
   signed stable release from this project. GitHub drafts, prereleases and
   source pushes do not qualify.
3. Read the version, checksum and preflight result. Stop on any signature,
   expiry, download or compatibility error. **Discard staged update** cancels
   staging when available.
4. Install is available only after wired recovery has been verified and the
   administrator has enabled it. Back up settings, check the version and hash,
   and give the separate **Install and reboot** confirmation. The router never
   applies updates unattended. See [the OTA and recovery policy](updates.md).

## 6. Aftercare and troubleshooting

To return an Archer C6 v3.20 to stock, see
[the illustrated TP-Link recovery procedure](stock-recovery.md). The stock
BIN goes into the TP-Link recovery page, not the LuCI flash form.

| What you see | Check first |
| --- | --- |
| Browser cannot reach LuCI after a restart | Keep Ethernet in a LAN port, turn off competing Wi-Fi temporarily if safe, and renew the PC's address. Use the LAN address of the installed configuration. |
| WAN port shows **Not Connected** | Check the WAN cable, port and upstream Ethernet link first. Changing DNS or PPPoE credentials cannot bring up the physical link. |
| Ethernet is up but PPPoE is refused | Compare against your known-good ISP profile: login, required VLAN, MAC and any MTU override. Keep the credentials private. |
| IP connection works but names do not | In **Settings → Internet → DNS resolver**, check the selected DNS profile against your ISP or VPN requirements. |
| Updates says no reachable stable release | Check whether the **router** has WAN, DNS and correct time, and whether [GitHub Releases](https://github.com/foxcornlab/better-firmware/releases) actually has a signed stable release. A laptop on a hotspot does not prove the router has WAN. |

![DNS resolver options in Internet settings](screenshots/current/dns-light-desktop.png)

For more detail, see [installation requirements](installation.md),
[feature availability](features.md) and [known issues](known-issues.md).
If your issue isn’t listed, [report it on GitHub](https://github.com/foxcornlab/better-firmware/issues/new?template=bug.md). Share your firmware version and hardware revision; don’t attach backups or post passwords.
