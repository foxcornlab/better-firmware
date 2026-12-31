#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
PIN=87d3c976cd79a0d068c232b141f03d5b40533a49
if [ ! -d upstream/luci-cortex ]; then
 mkdir -p upstream
 git clone https://github.com/dtechterminal/luci-cortex.git upstream/luci-cortex
 git -C upstream/luci-cortex checkout --detach "$PIN"
fi
if [ -d upstream/luci-cortex/.git ]; then
 test "$(git -C upstream/luci-cortex rev-parse HEAD)" = "$PIN"
fi
