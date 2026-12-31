#!/usr/bin/env python3
"""Compile adapted backend and exercise staged UCI only in the container."""
from pathlib import Path
import subprocess,json
ROOT=Path(__file__).resolve().parents[1]
CMD=['docker','--context','colima-c6-cortex','exec','c6-cortex-preview']
def run(*args):
    return subprocess.check_output(CMD+list(args),text=True).strip()
compile_result=run('/bin/sh','-c', '''set -e; count=0
for f in /usr/share/rpcd/ucode/cortex-*.uc /usr/share/rpcd/ucode/c6-*.uc /usr/sbin/cortex-clientid /usr/sbin/cortex-latency /usr/sbin/cortex-live; do
 ucode -c -o /tmp/cortex-syntax.uc "$f"; count=$((count+1))
done
for f in /usr/share/ucode/cortex/*.uc /usr/share/ucode/cortex/clientid/*.uc; do
 ucode -cmodule -o /tmp/cortex-syntax.uc "$f"; count=$((count+1))
done
echo "$count"
''')
def ubus(obj,method,args):
    return json.loads(run('ubus','call',obj,method,json.dumps(args)) or '{}')
# This session never leaves the local test process or gets written to a report.
sid=ubus('session','login',{'username':'root','password':''})['ubus_rpc_session']
def uci(method,args):
    return ubus('uci',method,dict(args,ubus_rpc_session=sid))
before=uci('get',{'config':'network'})
try:
    uci('add',{'config':'network','type':'interface','name':'cortex_test_probe','values':{'proto':'none','disabled':'1'}})
    staged=uci('get',{'config':'network','section':'cortex_test_probe'})
    assert staged['values']['disabled']=='1'
finally:
    uci('revert',{'config':'network'})
    assert uci('get',{'config':'network'})==before
    ubus('session','destroy',{'ubus_rpc_session':sid})
# Read through a fresh native UCI invocation; no commit or apply was called.
remaining=run('/bin/sh','-c','uci -q get network.cortex_test_probe || true')
assert remaining==''
js=list((ROOT/'overlay/www').rglob('*.js'))
for p in js:subprocess.run(['node','--check',str(p)],check=True,capture_output=True)
report={'ucode_compiled':int(compile_result),'javascript_syntax_checked':len(js),'uci_staged_roundtrip':'passed; add/read/revert in disposable container, no commit or apply','physical_router_access':False}
(ROOT/'reports/backend-tests.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
