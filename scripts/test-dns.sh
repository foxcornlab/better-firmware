#!/usr/bin/env bash
# Exercise real dnsmasq primary/fallback ordering, without using public DNS.
set -euo pipefail
cd "$(dirname "$0")/.."
ctx=()
if [[ -n "${C6_DOCKER_CONTEXT:-}" ]]; then ctx=(--context "$C6_DOCKER_CONTEXT"); fi
docker "${ctx[@]}" run --rm --network none --cap-drop ALL --platform linux/amd64 \
  openwrt/rootfs:x86-64-25.12.7@sha256:3701c47b037306375f9ef3c3276bf99e6200b1fbb8dba58c393605482191543c \
  /bin/sh -ec '
    mkdir -p /var/run
    dnsmasq --no-daemon --conf-file=/dev/null --bind-interfaces --listen-address=127.0.0.1 --port=5531 \
      --no-resolv --address=/router-dns-test.invalid/192.0.2.11 > /tmp/primary-log 2>&1 &
    primary=$!
    dnsmasq --no-daemon --conf-file=/dev/null --bind-interfaces --listen-address=127.0.0.1 --port=5532 \
      --no-resolv --address=/router-dns-test.invalid/192.0.2.22 > /tmp/alternate-log 2>&1 &
    alternate=$!
    resolver() {
      dnsmasq --no-daemon --conf-file=/dev/null --bind-interfaces --listen-address=127.0.0.1 --port=53 \
        --no-resolv --strict-order --cache-size=0 \
        --server=127.0.0.1#5531 --server=127.0.0.1#5532 > /tmp/resolver-log 2>&1 &
      forwarder=$!
      sleep 1
      kill -0 "$forwarder"
    }
    trap "cat /tmp/*-log >&2" EXIT
    resolver
    nslookup router-dns-test.invalid 127.0.0.1 | grep -F "192.0.2.11"
    kill "$primary" "$forwarder"
    wait "$primary" || :
    wait "$forwarder" || :
    kill -0 "$alternate"
    resolver
    nslookup -timeout=12 -retry=3 router-dns-test.invalid 127.0.0.1 | grep -F "192.0.2.22"
    trap - EXIT
    echo "Real dnsmasq used the configured primary and fell back to the alternate."
  '
