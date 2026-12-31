# Country and browser time zone inputs

These unmodified public-domain tables come from [IANA tzdb 2026e](https://data.iana.org/time-zones/tzdb-2026e/). `zone.tab` preserves per-country city names, including aliases; `backward` recognizes names older browsers return, and `iso3166.tab` supplies region labels if the browser cannot localize them. The overlay generator builds a compact local module. The wizard never makes an IP geolocation request. The actual POSIX clock/DST rules come from the installed OpenWrt LuCI time zone table.
