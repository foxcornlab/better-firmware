#!/usr/bin/env python3
"""Fetch the pinned OpenWrt ImageBuilder without reusing a partial download."""
import hashlib
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
NAME = 'openwrt-imagebuilder-25.12.7-ramips-mt7621.Linux-x86_64.tar.zst'
SHA256 = '942550b7cbc6bb891701e2c1bac2861515b0b3364df49c5af2466659b496bd3a'
MIRRORS = ('https://downloads.openwrt.org', 'https://mirror-03.infra.openwrt.org')
PATH = ROOT / 'downloads' / NAME


def verified(path):
    with path.open('rb') as image:
        return hashlib.file_digest(image, 'sha256').hexdigest() == SHA256


def main():
    PATH.parent.mkdir(exist_ok=True)
    if PATH.is_file() and verified(PATH):
        print('ImageBuilder checksum verified')
        return
    with TemporaryDirectory(dir=PATH.parent, prefix='imagebuilder-') as download:
        partial = Path(download) / NAME
        for mirror in MIRRORS:
            url = f'{mirror}/releases/25.12.7/targets/ramips/mt7621/{NAME}'
            result = subprocess.run([
                'curl', '--fail', '--silent', '--show-error', '--location',
                '--proto', '=https', '--proto-redir', '=https', '--connect-timeout', '15',
                '--speed-limit', '32768', '--speed-time', '45', '--max-time', '420',
                '--output', str(partial), url,
            ])
            if result.returncode == 0 and verified(partial):
                partial.replace(PATH)
                print('ImageBuilder checksum verified')
                return
            print(f'ImageBuilder download failed or did not match the pinned checksum: {mirror}', flush=True)
    raise SystemExit('No OpenWrt mirror returned the verified ImageBuilder archive.')


if __name__ == '__main__':
    main()
