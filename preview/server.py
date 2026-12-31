#!/usr/bin/env python3
"""Loopback-only proxy: real LuCI/Cortex assets, synthetic read-only telemetry.

The sole upstream is a disposable container at 127.0.0.1:8088. Unknown
mutations are denied; no request is forwarded to a physical router.
"""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import importlib.util,json,urllib.request,urllib.error,http.client,urllib.parse,shlex,copy,os
from state import State
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('demo',ROOT/'upstream/luci-cortex/tools/ui/screenshots.py')
demo=importlib.util.module_from_spec(spec);spec.loader.exec_module(demo)
system=json.loads((ROOT/'preview/system.json').read_text())
for s in demo.UCI['system'].values():
 if s['.type']=='system':s['hostname']='Archer-C6'
demo.UCI['network']['wan']={'.type':'interface','.name':'wan','.index':20,'.anonymous':False,'device':'wan','proto':'pppoe','username':'demo@example.net','password':'demo-not-a-real-key','mtu':'1480'}
demo.PASS_UCI.add('adblock-fast')
demo.PASS_UCI.add('cortex')
for c in demo.UCI.get('cortex',{}).values():
    if c.get('.type')=='setup':c['done']='1'
defaults=copy.deepcopy(demo.UCI)
defaults['adblock-fast']=json.loads((ROOT/'preview/adblock-defaults.json').read_text())
defaults['cortex']={'setup':{'.type':'setup','.name':'setup','.index':0,'.anonymous':False,'done':'1'},'ui':{'.type':'ui','.name':'ui','.index':1,'.anonymous':False,'device_icons':'0'}}
FRESH=os.environ.get('C6_PREVIEW_FRESH') == '1'
PORT=int(os.environ.get('C6_PREVIEW_PORT','8089'))
if FRESH:
    defaults['cortex']['setup']['done']='0'
    defaults['system']['ntp']['server'].append('time.cloudflare.com')
    for section in defaults['dhcp'].values():
        if section['.type']=='dnsmasq':
            section.update(server=['1.1.1.1','8.8.8.8'], noresolv='1', strictorder='1')
    defaults['network']['wan'].update(proto='dhcp')
    for k in ('username','password','mtu'): defaults['network']['wan'].pop(k,None)
    for s in defaults['wireless'].values():
        if s['.type']=='wifi-device' or s['.name'].startswith('default_radio'):s['disabled']='1'
fresh_state='setup-simulator-state.json' if PORT==8090 else f'setup-simulator-state-{PORT}.json'
state=State(defaults,ROOT/'.local'/(fresh_state if FRESH else 'simulator-state.json'))
WRITABLE={'wireless','network','firewall','dhcp','adblock-fast','cortex','system'}
READ_PASS={('session','login'),('session','access'),('session','get'),('luci','getFeatures'),('luci','getTimezones'),('luci','getInitList'),('luci','getLocaltime'),('luci','getMountPoints'),('luci.adblock-fast','getInitStatus'),('uci','get'),('uci','changes'),('uci','configs')}

class Server(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def upstream(self,body=None):
    headers={k:v for k,v in self.headers.items() if k.lower() not in ['host','content-length','connection','accept-encoding']}
    conn=http.client.HTTPConnection('127.0.0.1',8088,timeout=20)
    conn.request(self.command,self.path,body=body,headers=headers)
    r=conn.getresponse();data=r.read();result=(r.status,r.headers,data);conn.close();return result
 def rpc(self,c):
    p=c.get('params',[])
    if c.get('method')!='call' or len(p)<3:return self.forward_call(c)
    _,obj,method,*rest=p;args=rest[0] if rest else {}
    try:
      if obj=='uci' and (args.get('config') in state.values or method in ['changes','configs','apply','confirm']):
        if method not in ['get','changes','configs','apply','confirm'] and args.get('config') not in WRITABLE:raise demo.Deny('config is read only')
        try:ans=state.rpc(method,args)
        except (KeyError,ValueError):return {'jsonrpc':'2.0','id':c.get('id'),'result':[5]}
      elif obj=='luci.adblock-fast' and method=='getInitStatus':
        cfg=state.applied['adblock-fast'];enabled=cfg.get('config',{}).get('enabled')=='1'
        active=any(v.get('.type')=='file_url' and v.get('enabled')=='1' for v in cfg.values())
        ans={'adblock-fast':{'version':'1.2.4-r4','enabled':enabled,'running':enabled and active,'status':'statusSuccess' if enabled and active else 'statusStopped','entries':42000 if enabled and active else 0,'errors':[],'warnings':[],'file_url':[],'platform':{}}}
      elif obj=='c6.updates' and method=='check':ans={'simulated':True,'state':'no-release','message':'Demo: no installed update. Try staging an example update below.'}
      elif obj=='c6.mesh' and method=='status':ans={'supported':True,'simulated':True}
      elif obj=='luci-rpc' and method=='getWirelessDevices':
        ans=demo.wireless_devices()
        for name,radio in ans.items():
          for iface in radio.get('interfaces',[]):
            conf=state.applied['wireless'].get(iface.get('section'),{})
            iface.setdefault('config',{}).update({k:v for k,v in conf.items() if not k.startswith('.')})
      elif obj=='system' and method in system:ans=system[method]
      elif obj.startswith(('cortex.voice','g2425g.','cortex.gpon','cortex.update')):return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
      elif obj=='cortex.clientid' and method=='get_settings':ans={'device_icons':False}
      elif obj=='cortex.setup' and method=='status':
        ans={'done':state.applied['cortex']['setup'].get('done')=='1',
             'password_set':bool(state.applied['cortex']['setup'].get('mock_admin_set')) or not FRESH}
      elif FRESH and obj=='luci' and method=='setPassword':
        # Never save the supplied admin password or forward an account change.
        ok=args.get('username')=='root' and len(args.get('password','')) >= 8
        if ok:
          for cfg in (state.applied,state.values):cfg['cortex']['setup']['mock_admin_set']='1'
          state.persist()
        ans={'result':ok}
      elif FRESH and obj=='iwinfo' and method=='countrylist':
        ans={'results':[{'iso3166':'US','country':'United States'},{'iso3166':'IN','country':'India'}]}
      elif obj=='cortex.speedtest':return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
      elif obj=='iwinfo' and method=='freqlist':
        five='1' in str(args.get('device','')) or '5g' in str(args.get('device',''))
        channels=[36,40,44,48,149,153,157,161,165] if five else list(range(1,12))
        ans={'results':[{'channel':c,'mhz':5000+c*5 if five else 2407+c*5,'restricted':False,'flags':[]} for c in channels]}
      elif obj=='cortex.health' and method=='status':ans={'wans':{},'now':demo.NOW,'target':'Connectivity'}
      elif obj=='cortex.live' and method=='sample':ans={'devices':{},'now':demo.NOW}
      elif obj=='cortex.live' and method=='watch':ans={}
      elif obj=='cortex.isp' and method=='status':ans={'enabled':False}
      else:ans=demo.fixture(obj,method,args)
      if ans is demo.PASS:return self.forward_call(c)
      return {'jsonrpc':'2.0','id':c.get('id'),'result':[0,ans]}
    except demo.Deny:
      if obj=='uci' and method=='get' and args.get('config') not in demo.PASS_UCI:return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
      if (obj,method) in READ_PASS:return self.forward_call(c)
      return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
 def forward_call(self,c):
    # Forward only explicitly allowed reads/authentication to the localhost container.
    p=c.get('params',[])
    if c.get('method')=='call' and len(p)>=3 and (p[1],p[2]) not in READ_PASS:return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
    req=urllib.request.Request('http://127.0.0.1:8088/ubus/',data=json.dumps(c).encode(),headers={'Content-Type':'application/json'})
    try:return json.loads(urllib.request.urlopen(req,timeout=15).read())
    except Exception:return {'jsonrpc':'2.0','id':c.get('id'),'result':[4]}
 def handle_all(self):
    body=self.rfile.read(int(self.headers.get('Content-Length','0'))) if self.command=='POST' else None
    if self.command=='POST':
      origin=self.headers.get('Origin')
      if origin and origin!=f'http://127.0.0.1:{PORT}':self.send_error(403,'Local simulator origin required');return
    action=self.path.split('?',1)[0]
    if self.command=='POST' and action=='/simulator/reset':
      state.reset();self.send_response(303);self.send_header('Location','/cgi-bin/luci/admin/dashboard');self.end_headers();return
    if self.command=='POST' and '/admin/uci/' in action:
      operation=action.rsplit('/',1)[-1]
      if operation in ['apply_rollback','apply_unchecked','confirm','revert']:
        if operation.startswith('apply'):state.apply()
        elif operation=='revert':state.revert()
        code=204 if operation in ['apply_unchecked','confirm'] else 200
        self.send_response(code);self.send_header('Content-Type','application/json');self.end_headers()
        if code!=204:self.wfile.write(b'{}')
        return
    if self.path.startswith('/ubus') and body:
      calls=json.loads(body);data=json.dumps([self.rpc(c) for c in calls] if isinstance(calls,list) else self.rpc(calls)).encode()
      self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data);return
    if self.command=='POST' and self.path.startswith('/cgi-bin/cgi-exec'):
      try:
        form=urllib.parse.parse_qs((body or b'').decode())
        answer,ctype=demo.cgi_exec(shlex.split(form.get('command',[''])[0]))
        self.send_response(200);self.send_header('Content-Type',ctype);self.end_headers();self.wfile.write(answer.encode());return
      except (demo.Deny,ValueError):
        self.send_error(403,'Simulator is read only');return
    if self.command=='POST':
      form=urllib.parse.parse_qs((body or b'').decode(),keep_blank_values=True)
      if not (self.path.startswith('/cgi-bin/luci') and set(form)=={'luci_username','luci_password'}):
        self.send_error(403,'Simulator is read only');return
    status,headers,data=self.upstream(body)
    if 'text/html' in headers.get('Content-Type','') and b'<body' in data:
      banner=b'<style>body{padding-bottom:calc(var(--c6-sim-height,64px) + 12px)!important}.u-ebar,.u-toast{bottom:calc(var(--c6-sim-height,64px) + 8px)!important}.c6-sim-bar{position:fixed;bottom:0;left:0;right:0;z-index:99999;background:#0b3438;color:#e1ffff;padding:8px 12px;font:12px sans-serif;display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center}.c6-sim-bar button{background:#e1ffff;color:#0b3438;border:0;border-radius:4px;padding:5px 9px;cursor:pointer}.c6-sim-bar form{margin:0}</style><aside class="c6-sim-bar"><span>BETTER FIRMWARE SIMULATOR / Changes are saved locally. Use test credentials only. No router connected.</span><form method="post" action="/simulator/reset"><button type="submit">Reset simulator</button></form></aside><script>new ResizeObserver(es=>document.documentElement.style.setProperty("--c6-sim-height",es[0].target.getBoundingClientRect().height+"px")).observe(document.querySelector(".c6-sim-bar"));</script>'
      data=data.replace(b'</body>',banner+b'</body>')
    self.send_response(status)
    for k,v in headers.items():
      if k.lower() not in ['content-length','transfer-encoding','connection']:self.send_header(k,v)
    self.end_headers();self.wfile.write(data)
 do_GET=handle_all
 do_POST=handle_all

if __name__=='__main__':
 print(f'Better Firmware preview: http://127.0.0.1:{PORT}/cgi-bin/luci/admin/dashboard',flush=True)
 ThreadingHTTPServer(('127.0.0.1',PORT),Server).serve_forever()
