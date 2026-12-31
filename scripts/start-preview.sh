#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
CTX=${C6_DOCKER_CONTEXT:-colima-c6-cortex}
export C6_DOCKER_CONTEXT="$CTX"
bash scripts/fetch-source.sh
if ! docker --context "$CTX" info >/dev/null 2>&1; then
 if ! command -v colima >/dev/null; then echo "Start Docker and use C6_DOCKER_CONTEXT=default on Linux." >&2; exit 1; fi
 colima start c6-cortex --activate=false --cpu 4 --memory 6 --disk 30 --vm-type vz --vz-rosetta --mount "$ROOT:w"
fi
if ! docker --context "$CTX" container inspect c6-cortex-preview >/dev/null 2>&1; then
 docker --context "$CTX" run -d --name c6-cortex-preview --platform linux/amd64 \
  -p127.0.0.1:8088:80 \
  openwrt/rootfs:x86-64-25.12.7@sha256:3701c47b037306375f9ef3c3276bf99e6200b1fbb8dba58c393605482191543c \
  /bin/sh -c 'mkdir -p /var/run /var/lock /tmp; sleep infinity'
else
 docker --context "$CTX" start c6-cortex-preview >/dev/null
fi
if ! docker --context "$CTX" exec c6-cortex-preview apk info -e luci-app-statistics >/dev/null 2>&1; then
 docker --context "$CTX" exec c6-cortex-preview apk add luci uhttpd rpcd-mod-ucode \
  ucode-mod-fs ucode-mod-uci ucode-mod-ubus ucode-mod-math ucode-mod-socket ucode-mod-uloop ucode-mod-rtnl ucode-mod-digest \
  luci-app-adblock-fast luci-app-nlbwmon luci-proto-wireguard luci-lib-uqr luci-app-statistics \
  collectd-mod-interface collectd-mod-iwinfo collectd-mod-cpu collectd-mod-memory collectd-mod-load collectd-mod-rrdtool
fi
if ! docker --context "$CTX" exec c6-cortex-preview ubus list >/dev/null 2>&1; then
 docker --context "$CTX" exec -d c6-cortex-preview /sbin/ubusd
fi
python3 scripts/prepare_overlay.py
python3 preview/prepare.py
if ! curl -fsS -o /dev/null http://127.0.0.1:8088/cgi-bin/luci/; then
 docker --context "$CTX" exec -d c6-cortex-preview /usr/sbin/uhttpd -f -h /www -p0.0.0.0:80 -x/cgi-bin -u/ubus
fi
if curl -fsS -o /dev/null http://127.0.0.1:8089/cgi-bin/luci/; then
 echo 'Preview already running: http://127.0.0.1:8089/cgi-bin/luci/admin/dashboard'
else
 exec python3 preview/server.py
fi
