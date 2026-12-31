#!/usr/bin/env bash
# Real usign and jsonfilter; mock GitHub and sysupgrade in a networkless disposable container.
set -euo pipefail
cd "$(dirname "$0")/.."
ctx=()
if [[ -n "${C6_DOCKER_CONTEXT:-}" ]]; then ctx=(--context "$C6_DOCKER_CONTEXT"); fi
docker "${ctx[@]}" run --rm --network none --cap-drop ALL --platform linux/amd64 \
  -v "$PWD:/project:ro" \
  openwrt/rootfs:x86-64-25.12.7@sha256:3701c47b037306375f9ef3c3276bf99e6200b1fbb8dba58c393605482191543c \
  /bin/sh /project/scripts/test-ota-in-container.sh
