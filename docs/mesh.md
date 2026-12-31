# Experimental OpenWrt 802.11s mesh

OpenWrt's mesh-capable wpad variant supports 802.11s and SAE. The C6 development
image includes `wpad-mesh-mbedtls` in place of `wpad-basic-mbedtls`. The UI stages
standard OpenWrt wireless UCI: mode mesh, mesh_id, SAE key, network lan,
mesh_fwding and a fixed channel. No mesh interface is enabled by default.

This is not a recreation of TP-Link OneMesh/EasyMesh pairing. A stock TP-Link
mesh satellite must not be assumed compatible. OpenWrt peers need compatible
802.11s hardware/driver support. Source/package support does not prove this
particular C6 has been tested; the port currently has no physical mesh results.

The page checks whether `iw phy` reports a mesh interface mode. That is an initial
capability check, not proof that the selected radio can run the desired AP/mesh
combination. Test the selected PHY, band and channel on hardware. Use the same
mesh ID, SAE password, fixed channel and channel width on all peers; respect the
local regulatory domain. Changing a radio channel also affects its AP interfaces.

The mesh interface joins LAN. On a satellite bridge, turn off DHCP and use an
appropriate management address; keep one DHCP server for the LAN. Avoid a second
Ethernet path that forms a bridging loop unless loop prevention has been designed
and tested. Do not enable mesh across an untrusted peer or expose LAN unnecessarily.

802.11s is wireless backhaul. Client roaming is a separate feature: 802.11r/k/v
configuration and device compatibility need their own tests. This port does not
claim seamless roaming, automatic topology optimization or centralized management.
The simulator saves configuration only and never creates a radio link.

The Mesh form shows radio, mesh ID, password and fixed channel only while
backhaul is enabled. Disabling mesh retains those settings and does not change
the radio channel. The wiring and DHCP notes can be expanded below the form.
