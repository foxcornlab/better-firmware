#!/usr/bin/env python3
from pathlib import Path
import urllib.request,hashlib
ROOT=Path(__file__).resolve().parents[1]
name='openwrt-imagebuilder-25.12.7-ramips-mt7621.Linux-x86_64.tar.zst'
p=ROOT/'downloads'/name;p.parent.mkdir(exist_ok=True)
if not p.exists():urllib.request.urlretrieve('https://downloads.openwrt.org/releases/25.12.7/targets/ramips/mt7621/'+name,p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='942550b7cbc6bb891701e2c1bac2861515b0b3364df49c5af2466659b496bd3a'
print('ImageBuilder checksum verified')
