#!/usr/bin/env python3
"""Inspect built binaries, including their extracted SquashFS contents."""
from pathlib import Path
import subprocess,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
CMD=['docker','--context','colima-c6-cortex','exec','-u','0','c6-cortex-build']
IB='/home/builder/imagebuilder'
def run(*args):return subprocess.check_output(CMD+list(args),text=True)
assert (ROOT/'reports/build-exit-code').read_text().strip()=='0'
profiles=json.loads((ROOT/'artifacts/profiles.json').read_text())
profile=profiles['profiles']['tplink_archer-c6-v3'];limit=profile['file_size_limits']['image']
prefix='openwrt-25.12.7-better-firmware-dev-ramips-mt7621-tplink_archer-c6-v3'
images=[]
for im in profile['images']:
    if not im['name'].startswith(prefix+'-'):continue
    p=ROOT/'artifacts'/im['name'];b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
    assert h==im['sha256'] and len(b)==im['size'] and len(b)<limit
    images.append({'type':im['type'],'file':p.name,'bytes':len(b),'mib':round(len(b)/1048576,3),'sha256':h,'below_profile_limit_bytes':limit-len(b)})
sysimage=next(i for i in images if i['type']=='sysupgrade')
b=(ROOT/'artifacts'/sysimage['file']).read_bytes();offset=b.find(b'hsqs');assert offset>=0
path='/project/artifacts/'+sysimage['file']
run('rm','-f','/tmp/c6-cortex-image-metadata.json')
run(IB+'/staging_dir/host/bin/fwtool','-i','/tmp/c6-cortex-image-metadata.json',path)
metadata=json.loads(run('cat','/tmp/c6-cortex-image-metadata.json'))
assert 'tplink,archer-c6-v3' in metadata.get('new_supported_devices',metadata['supported_devices'])
assert metadata['version']['board']=='tplink_archer-c6-v3'
(ROOT/'reports/firmware-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
dest='/home/builder/c6-verified-root'
run('rm','-rf',dest)
extraction=run(IB+'/staging_dir/host/bin/unsquashfs4','-d',dest,'-o',str(offset),path)
(ROOT/'reports/squashfs-inspection.log').write_text(extraction)
manifest=json.loads((ROOT/'reports/overlay-manifest.json').read_text())
hashes=run('sha256sum',*[dest+'/'+rel for rel in manifest])
actual={line.split('  ',1)[1][len(dest)+1:]:line.split('  ',1)[0] for line in hashes.splitlines()}
mismatch=[rel for rel,h in manifest.items() if actual.get(rel)!=h]
assert not mismatch,mismatch
packages=(ROOT/'artifacts'/(prefix+'.manifest')).read_text().splitlines()
assert not any(row.startswith(('g2425g-','asterisk','snort','cwmp','tailscale','amneziawg')) for row in packages)
report={'build_exit':0,'base_version':profiles['version_number'],'target':profiles['target'],'profile':'tplink_archer-c6-v3','kernel':profiles['linux_kernel']['version'],'profile_image_limit_bytes':limit,'images':images,'squashfs_offset':offset,'extracted_overlay_files_verified':len(manifest),'overlay_mismatches':mismatch,'official_packages':len(packages),'hardware_tested':False,'live_router_changed':False}
(ROOT/'reports/build-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
