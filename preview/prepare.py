#!/usr/bin/env python3
"""Documentation-only fixtures for a local disposable OpenWrt container."""
from pathlib import Path
import importlib.util, json, subprocess, os
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cortex_demo',ROOT/'upstream/luci-cortex/tools/ui/screenshots.py')
demo=importlib.util.module_from_spec(spec);spec.loader.exec_module(demo)
for s in demo.UCI['system'].values():
    if s['.type']=='system':s['hostname']='Archer-C6'
board=demo.board();board.update(model='TP-Link Archer C6 v3 · Simulator',board_name='tplink,archer-c6-v3',hostname='Archer-C6',system='MediaTek MT7621 · simulated',kernel='6.12.122 · userspace preview')
board['release']={'distribution':'OpenWrt','version':'25.12.7','description':'OpenWrt 25.12.7 · Cortex C6 development','revision':'C6-preview','target':'ramips/mt7621'}
info=demo.sysinfo();info['memory']['total']=128*1024*1024
(ROOT/'preview/system.json').write_text(json.dumps({'board':board,'info':info}))
(ROOT/'preview/system.uc').write_text("""'use strict';
import {readfile} from 'fs';
return {'system':{board:{call:function(){return json(readfile('/tmp/preview-system.json')).board;}},info:{call:function(){return json(readfile('/tmp/preview-system.json')).info;}}}};
""")
cmd=['docker','--context',os.environ.get('C6_DOCKER_CONTEXT','colima-c6-cortex')]
subprocess.run(cmd+['cp',str(ROOT/'overlay')+'/.','c6-cortex-preview:/'],check=True)
subprocess.run(cmd+['cp',str(ROOT/'preview/system.json'),'c6-cortex-preview:/tmp/preview-system.json'],check=True)
subprocess.run(cmd+['cp',str(ROOT/'preview/system.uc'),'c6-cortex-preview:/usr/share/rpcd/ucode/preview-system.uc'],check=True)
# Use the same documentation network as upstream's screenshot fixture.
batch=[]
config_dir=ROOT/'preview/config'
config_dir.mkdir(exist_ok=True)
for conf,sections in demo.UCI.items():
    if conf.startswith('g2425g') or conf in ['cortex-update']: continue
    lines=[]
    for sid,opts in sections.items():
        lines.append(f"config {opts['.type']} '{sid}'")
        for k,v in opts.items():
            if k.startswith('.'):continue
            for value in v if isinstance(v,list) else [v]:
                esc=str(value).replace("'","'\\''")
                lines.append(f"\t{'list' if isinstance(v,list) else 'option'} {k} '{esc}'")
    (config_dir/conf).write_text('\n'.join(lines)+'\n')
subprocess.run(cmd+['cp',str(config_dir)+'/.','c6-cortex-preview:/etc/config/'],check=True)
subprocess.run(cmd+['exec','c6-cortex-preview','/bin/sh','-c','touch /etc/config/cortex'],check=True)
batch+=['set cortex.setup=setup',"set cortex.setup.done='1'",'set luci.main.mediaurlbase=/luci-static/cortex','commit luci','commit cortex']
subprocess.run(cmd+['exec','-i','c6-cortex-preview','uci','batch'],input='\n'.join(batch)+'\n',text=True,check=True)
subprocess.run(cmd+['exec','c6-cortex-preview','/bin/sh','-c','killall rpcd; rm -f /tmp/luci-indexcache*'],check=False)
subprocess.run(cmd+['exec','-d','c6-cortex-preview','/sbin/rpcd'],check=True)
