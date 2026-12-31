# RAM and storage

These are separate measurements: RAM is working memory, writable flash is
where settings and additional packages live, and download size is the size of
the firmware file before flashing.

| Metric | Better Firmware v0.2.0 |
| --- | --- |
| Factory image download | 9.70 MiB (10,166,819 bytes) |
| Sysupgrade image download | 9.69 MiB (10,158,646 bytes) |
| RAM visible to the OS | 115.91 MiB |
| RAM used (LuCI “Used”) | 76.20 MiB |
| RAM available (LuCI “Total Available”) | 30.03 MiB |
| Writable flash used | 352 KiB of 5.63 MiB |
| Writable flash remaining | About 5.29 MiB |

Live readings are a snapshot from **Status → Overview** on the physical Archer C6 US v3.20, about 4 hours 27 minutes after boot on 1 January 2027. The WAN was offline; this was not a load test. LuCI lists available memory and used memory separately; they need not add up to the total. The writable flash figure excludes the read-only firmware filesystem.

Image sizes are for the build in the [Archer C6 US v3.20 test record](validation/archer-c6-us-v3.20.md).
They don’t tell you how much free space you’ll have after installation.

To check your router, open **Advanced → Status → Overview** in LuCI and look
under **Memory** and **Storage**. Use **Total Available** for memory, and **Disk
space** for writable storage (not **Temp space**, which uses RAM).
Compare readings after the router has settled after boot; Wi-Fi clients,
background services and added packages can change them.

[Back to Better Firmware](../README.md) · [Screenshot gallery](gallery.md)
