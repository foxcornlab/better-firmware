# Restore TP-Link stock firmware on the Archer C6 v3.20

This is the **wired TP-Link bootloader recovery** procedure, not LuCI's
**Backup / Flash Firmware** screen. The project maintainer used TP-Link
Recovery to restore stock on one **Archer C6 US v3.20**. The four screenshots
below are cropped from [SMB iT’s Archer C6 v3 recovery video](https://youtu.be/0jQv3l8oLE8);
they show the recovery page and the stock interface, not Better Firmware.

> [!IMPORTANT]
> Before starting, have a copy of your ISP settings and the official firmware
> for the model, hardware revision and region printed on your router. Do not
> use this procedure for a C6 v2, v4, or a different model. Never interrupt an
> update already in progress or force-flash a rejected image.

## 1. Get the stock file and connect by Ethernet

- Download the stock package from the [TP-Link Archer C6 V3.20 download page](https://www.tp-link.com/in/support/download/archer-c6/v3.20/)
  or TP-Link's support page for your purchase region. Extract the **.bin** from
  the ZIP and save it locally before taking the router offline. The maintainer
  recovered **US 1.0.16 Build 20230828**. The video uses an older build; do not
  copy its filename, use the BIN linked in the video description, or treat
  the version shown in it as a recommendation.
- Connect the computer to a **yellow LAN port**, not the blue WAN port. Do not
  rely on the router's Wi-Fi for the recovery connection. A phone would need
  a compatible wired Ethernet adapter; uploading from a phone has not been
  verified here.

## 2. Set a temporary wired address if needed

If the Ethernet adapter does not already get an address in `192.168.0.x`,
set it to **192.168.0.66** with subnet mask **255.255.255.0** (prefix length
**24**). For this direct cable connection, leave gateway and DNS blank. On
Windows, open **Control Panel → Network Connections → Ethernet Properties →
Internet Protocol Version 4 (TCP/IPv4)**. Change the Ethernet adapter only.

![Ethernet IPv4 properties with 192.168.0.66 and subnet mask 255.255.255.0](screenshots/stock-recovery/wired-ipv4.png)

[Cropped video frame, 2:27](https://youtu.be/0jQv3l8oLE8?t=147).

## 3. Enter recovery and open the upload page

Open **`http://192.168.0.1/`** over Ethernet. If the router is already in
recovery, continue when the plain TP-Link page showing **New Firmware File**,
**Browse**, and **Upgrade** appears. An ordinary TP-Link login page or LuCI
dashboard is not recovery mode. In the video, the router starts out unable
to boot normally; the page appears after assigning the wired address and
refreshing. Assigning the address makes the recovery page reachable; it does
not switch a normally running router into recovery.

If the router boots normally instead, the
[OpenWrt Archer C6 v3 support notes](https://lists.infradead.org/pipermail/lede-commits/2021-June/010910.html)
describe recovery entry on this hardware family by interrupting startup with
four power cycles before boot completes. Do this only when **no update is in
progress**, then leave the router powered on and reopen the local address.
Stop if the recovery page does not appear; recheck the Ethernet setup and
the [TP-Link recovery guide](https://www.tp-link.com/in/support/faq/1482/)
instead of altering the firmware file. A browser link cannot put the router
into recovery mode.

![TP-Link recovery upload form with Browse and Upgrade](screenshots/stock-recovery/recovery-upload.png)

[Cropped video frame, 2:41](https://youtu.be/0jQv3l8oLE8?t=161).

## 4. Upload the matching stock BIN

Choose **Browse**, select the extracted official **.bin**, then choose
**Upgrade**. If the page rejects the file, stop. While the progress bar runs,
**leave power and Ethernet connected**. The page may temporarily disappear
while the router restarts. Wait for it to finish before retrying the address.

![TP-Link recovery upload in progress](screenshots/stock-recovery/upgrade-progress.png)

[Cropped video frame, 4:30](https://youtu.be/0jQv3l8oLE8?t=270).

## 5. Verify stock and restore your settings

Restore automatic IP and DNS on the computer's Ethernet adapter. Reopen the
router and check its hardware and firmware versions under **Advanced →
System Tools → Firmware Upgrade**. Confirm the stock version you intended
to install, then re-enter your ISP settings if needed and verify internet
access. Do not import a Better Firmware backup into TP-Link stock.

![Stock Device Information showing Firmware Version and Archer C6 v3.20 Hardware Version](screenshots/stock-recovery/stock-device-info.png)

[Cropped video frame, 8:34](https://youtu.be/0jQv3l8oLE8?t=514). This is the
version displayed in the demonstration, not a download recommendation.
