# Better Firmware benchmarks

![Wired LAN baseline: 120 of 120 replies, 1 ms p95 at Windows timer resolution, and a 100 Mbps negotiated link](assets/lan-baseline.svg)

**Measured on hardware, 1 January 2027:** TP-Link Archer C6 US v3.20,
Better Firmware v0.2.0 candidate ([source commit](https://github.com/foxcornlab/better-firmware/commit/2a44c174b8c8eb2fc62525c829316eca33ee7fcf)),
OpenWrt 25.12.7. A Windows computer was plugged into LAN 2. LuCI reported a
100 Mbps link on that port. Wi-Fi on the computer carried its separate hotspot
connection; the pings took the directly connected Ethernet route to the router.

| Windows ICMP to the router | Received / sent | Loss | Reported below 1 ms | p95 / max |
| --- | ---: | ---: | ---: | ---: |
| 32-byte payload | 75 / 75 | 0% | 53 / 75 | 1 ms / 1 ms |
| 1,400-byte payload, IPv4 don’t fragment | 45 / 45 | 0% | 34 / 45 | 1 ms / 1 ms |
| Both runs | **120 / 120** | **0%** | **87 / 120** | **1 ms / 1 ms** |

p95 is the nearest-rank percentile of the displayed times. Windows reports
whole milliseconds or `<1 ms`; the numbers do not provide sub-millisecond
precision. The 100 Mbps figure is physical link negotiation, not throughput.

## What this does not measure

This low-rate check measures how the router answers wired LAN pings.
It does not measure WAN/NAT forwarding speed, Wi‑Fi throughput, latency under
sustained load, or whether v0.2.1 boots. The Archer reported WAN offline
during the check. No ISP speed test or full stress run was performed.

## Repeat the baseline

Plug directly into a LAN port. In Windows PowerShell, replace the example
address with the router’s current LAN address. Run once without other test
traffic, and check the negotiated link in **Ports** before comparing results.

```powershell
ping -n 75 -w 800 -l 32 192.168.1.1
ping -n 45 -w 800 -l 1400 -f 192.168.1.1
```

## Throughput and load: the next test

Use two endpoints you control and a quiet test window. A short one-way
test first, followed by the reverse direction, keeps the setup repeatable.

| Test | Put the endpoints here | Record |
| --- | --- | --- |
| Wired switching | One endpoint on each of two LAN ports | Receive Mbps in both directions and the negotiated link rates |
| Routed WAN/NAT | A wired LAN client and a private WAN-side server on an isolated link | Receive Mbps, packet loss, CPU load and offload/SQM settings |
| Wi‑Fi | Wired LAN server and a Wi‑Fi client | Mbps, band, channel width, distance and, if available, signal |
| Latency under load | The same wired path, with a ping stream while throughput runs | Idle vs. loaded p95, loss, recovery and disconnects |

Use gigabit-capable endpoints for gigabit tests. On the server run
`iperf3 -s`. On the client run `iperf3 -c <server-ip> -t 30 -J`, then
repeat with `-R` for the reverse direction. Repeat each direction three times
and compare the median receiver rate. Record firmware version and retain
aggregate data, not host names, MAC addresses, or configuration backups.
See the [official iperf3 options](https://software.es.net/iperf/invoking.html).

[Back to Better Firmware](../README.md) · [Hardware test record](validation/archer-c6-us-v3.20.md)
