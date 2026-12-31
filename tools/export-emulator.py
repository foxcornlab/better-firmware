"""Export static LuCI templates/assets and synthetic replies from isolated C6 fixture."""
import argparse,importlib.util,json,re,sys
from urllib.parse import urlsplit,unquote,parse_qs
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument('--base', default='http://127.0.0.1:8090')
p.add_argument('--out', type=Path, required=True)
p.add_argument('--fixture-server', type=Path, required=True, help='Path to the local project preview/server.py')
a=p.parse_args()
base=a.base.rstrip('/')
assert re.fullmatch(r'http://127\.0\.0\.1:\d{4,5}',base), 'Only a local isolated fixture is supported'
out=a.out
pages = ('dashboard','clients','topology','ports','settings/overview','settings/wifi','settings/internet','settings/networks','settings/cybersecure','settings/mesh','settings/updates','settings/management','settings/policy/zones')
replies=[]
assets={}
templates={}
extra={}
def key(obj,method,args):
 return (obj,method,json.dumps(args,sort_keys=True,separators=(',',':')))
def clean_template(html):
 # Auth material from the disposable fixture is not distributed.
 html=re.sub(r'(?i)(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])','0'*32,html)
 html=re.sub(r'<style>body\{padding-bottom:calc\(var\(--c6-sim-height,64px\).*?</script>','',html,flags=re.S)
 # The static host serves everything beneath this installation-specific path.
 html=re.sub(r'(?<![\w/])/((?:luci-static|cgi-bin|ubus)(?:/|(?=[\x22\x27])))',r'__BF_SCOPE__\1',html)
 html=re.sub(r'\\/((?:luci-static|cgi-bin|ubus))(?=\\/)',r'__BF_SCOPE__\1',html)
 html=re.sub(r'(<meta name="cx-remote" content=")[^"]+',r'\g<1>127.0.0.1',html)
 html=html.replace('</head>','<script src="__BF_SCOPE__lab.js" defer></script><link rel="stylesheet" href="__BF_SCOPE__lab.css"></head>')
 return html

with sync_playwright() as pw:
 b=pw.chromium.launch()
 c=b.new_context(viewport={'width':1440,'height':980},color_scheme='light')
 c.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).netloc==urlsplit(base).netloc else r.abort())
 page=c.new_page()
 # Response bodies are collected synchronously through route.fetch so navigations cannot evict them.
 def intercept(route):
  req=route.request; path=unquote(urlsplit(req.url).path)
  if urlsplit(req.url).netloc != urlsplit(base).netloc:
   route.abort();return
  try:
   resp=route.fetch(max_redirects=0); body=resp.body()
  except Exception:
   route.abort();return
  if resp.ok:
   if path.startswith('/luci-static/') and '..' not in Path(path).parts:
    assets[path]=body
   if '/ubus' in path and req.method=='POST':
    try:
     sent=json.loads(req.post_data); got=json.loads(body)
     for call,reply in zip(sent if isinstance(sent,list) else [sent], got if isinstance(got,list) else [got]):
      if call.get('method')=='call' and len(call.get('params',[]))>2:
       _,obj,method,*aa=call['params']; args=(aa[0] if aa else {}) or {}
       if obj not in ('session',) and reply.get('result',[4])[0]==0:
        result=reply['result'][1] if len(reply['result'])>1 else {}
        replies.append((key(obj,method,args),result))
    except (ValueError,AttributeError,TypeError,KeyError,IndexError):
     pass
   elif path.startswith('/cgi-bin/cgi-exec') and req.method=='POST':
    if req.post_data: extra['cgi:'+parse_qs(req.post_data).get('command',[''])[0]]=[resp.headers.get('content-type','text/plain'),body.decode(errors='replace')]
   elif path.endswith('/admin/menu') or '/luci-static/resources/i18n/' in path:
    extra[path]=[resp.headers.get('content-type','application/json'),body.decode(errors='replace')]
  route.fulfill(response=resp,body=body)
 page.route('**/*',intercept)
 def visit(name):
  r=page.goto(base+'/cgi-bin/luci/admin/'+name,wait_until='networkidle')
  login=page.get_by_role('button',name='Sign In',exact=True)
  if login.count():
   login.click();page.wait_for_load_state('networkidle')
   r=page.request.get(base+'/cgi-bin/luci/admin/'+name)
  page.locator('#view').wait_for()
  if '/admin/'+name not in urlsplit(page.url).path: raise RuntimeError(page.url)
  raw=r.text()
  assert '#view' in raw or 'id="view"' in raw
  templates[name]=clean_template(raw)
  page.wait_for_timeout(500)
  print(name,len(raw),len(assets),len(replies),flush=True)
 for name in pages:
  visit(name)
  for label in ({'settings/internet':['PPPoE'],'settings/wifi':['Cortex']}.get(name,[])):
   button=page.get_by_text(label,exact=True).first
   if button.is_visible(): button.click(); page.wait_for_timeout(600)
 b.close()
for name,html in templates.items():
 f=out/'pages'/ (name.replace('/','-')+'.html'); f.parent.mkdir(parents=True,exist_ok=True)
 f.write_text(html)
for path,data in assets.items():
 f=out/path.lstrip('/');f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(data)
result={}
for (obj,method,args),reply in replies:
 result.setdefault(obj+'.'+method,{})[args]=reply
for key,val in list(extra.items()):
 if len(val[1]) > 1500000: del extra[key]
(out/'data').mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('synthetic_fixture',a.fixture_server.resolve())
sys.path.insert(0,str(a.fixture_server.resolve().parent))
fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
(out/'data'/'defaults.json').write_text(json.dumps(fixture.defaults,ensure_ascii=True,separators=(',',':')))
(out/'data'/'fixtures.json').write_text(json.dumps({'rpc':result,'extra':extra,'pages':pages},ensure_ascii=True,separators=(',',':')))
print('Exported real LuCI templates:',len(templates),'assets:',len(assets),'fixture groups:',len(result),flush=True)
