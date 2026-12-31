#!/bin/bash
set -euo pipefail
trap 'echo $? > /project/reports/build-exit-code' EXIT
echo running > /project/reports/build-exit-code
cd /home/builder
if [ ! -d imagebuilder ]; then
 mkdir imagebuilder
 tar --zstd -xf /project/downloads/openwrt-imagebuilder-25.12.7-ramips-mt7621.Linux-x86_64.tar.zst -C imagebuilder --strip-components=1
fi
cd imagebuilder
# This builder is dedicated to this profile. Remove generated output from older
# project names so ImageBuilder's metadata scan cannot mix historical images.
mkdir -p bin/targets/ramips/mt7621
rm -f bin/targets/ramips/mt7621/openwrt-*-tplink_archer-c6-v3* bin/targets/ramips/mt7621/profiles.json bin/targets/ramips/mt7621/sha256sums
PACKAGES='-wpad-basic-mbedtls wpad-mesh-mbedtls iw luci luci-ssl luci-proto-wireguard luci-lib-uqr luci-app-adblock-fast luci-app-nlbwmon luci-app-statistics collectd-mod-interface collectd-mod-iwinfo collectd-mod-cpu collectd-mod-memory collectd-mod-load collectd-mod-rrdtool rpcd-mod-ucode ucode-mod-fs ucode-mod-uci ucode-mod-ubus ucode-mod-math ucode-mod-socket ucode-mod-uloop ucode-mod-rtnl ucode-mod-digest curl uclient-fetch kmod-nft-offload'
make image PROFILE=tplink_archer-c6-v3 PACKAGES="$PACKAGES" FILES=/project/overlay EXTRA_IMAGE_NAME=better-firmware-dev DISABLED_SERVICES='adblock-fast' 2>&1 | tee /project/reports/imagebuilder.log
cp bin/targets/ramips/mt7621/* /project/artifacts/
compgen -G '/project/artifacts/*factory.bin' >/dev/null
