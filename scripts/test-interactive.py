#!/usr/bin/env python3
"""Browser edits, reload persistence and contained scrolling in the simulator."""
from pathlib import Path
import json,urllib.request,http.client,atexit,sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8089';results=[];errors=[]
failures=[]
def finish():
 report={'results':results,'page_errors':errors,'failures':failures,'full_suite_passed':not failures and not errors,'physical_router_access':False}
 (ROOT/'reports/interactive-tests.json').write_text(json.dumps(report,indent=2)+'\n')
original_hook=sys.excepthook
def on_error(kind,value,tb):
 failures.append(str(value));original_hook(kind,value,tb)
sys.excepthook=on_error
atexit.register(finish)
def rpc(method,args):
 q={'jsonrpc':'2.0','id':1,'method':'call','params':['0'*32,'uci',method,args]}
 return json.loads(urllib.request.urlopen(urllib.request.Request(BASE+'/ubus/',data=json.dumps(q).encode())).read())['result'][1]
def reset():
 c=http.client.HTTPConnection('127.0.0.1',8089);c.request('POST','/simulator/reset',body=b'')
 r=c.getresponse();r.read();assert r.status==303;c.close()
reset()
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True);ctx=browser.new_context(viewport={'width':1440,'height':1000},color_scheme='dark')
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 def visit(path):
  page.goto(BASE+'/cgi-bin/luci/admin/'+path,wait_until='networkidle')
  if page.get_by_role('button',name='Sign In',exact=True).count():page.get_by_role('button',name='Sign In',exact=True).click();page.wait_for_load_state('networkidle')
  page.locator('#view').wait_for();page.wait_for_timeout(400)
 def apply():
  with page.expect_response(lambda r:'/admin/uci/apply_' in r.url and r.status in [200,204],timeout=15000):
   page.get_by_role('button',name='Apply Changes',exact=True).click()
  page.get_by_text('Changes applied',exact=True).wait_for(timeout=20000)
  assert not any(rpc('changes',{})['changes'].values())
 visit('settings/wifi');page.get_by_text('Cortex',exact=True).first.click()
 page.get_by_role('textbox',name='WiFi Name',exact=True).fill('C6 Simulator Lab')
 page.locator('input[type=password]').last.fill('example-wifi-key')
 apply();visit('settings/wifi');assert page.get_by_text('C6 Simulator Lab',exact=True).count()
 results.append({'test':'WiFi name/password Apply and reload','passed':True})
 visit('settings/internet');page.get_by_text('PPPoE',exact=True).first.click()
 page.get_by_role('textbox',name='Username',exact=True).fill('lab-user@example.net')
 page.locator('input[type=password]').last.fill('example-pppoe-key')
 page.get_by_role('textbox',name='MTU',exact=True).fill('1472');apply()
 visit('settings/internet');page.get_by_text('PPPoE',exact=True).first.click()
 assert page.get_by_role('textbox',name='Username',exact=True).input_value()=='lab-user@example.net'
 assert page.get_by_role('textbox',name='MTU',exact=True).input_value()=='1472'
 results.append({'test':'PPPoE username/password/MTU Apply and reload','passed':True})
 visit('settings/cybersecure')
 page.get_by_role('switch',name='Ad Blocking',exact=True).check()
 page.get_by_role('checkbox',name='Hagezi - Pro',exact=True).check();apply()
 visit('settings/cybersecure');assert page.get_by_role('switch',name='Ad Blocking',exact=True).is_checked()
 assert page.get_by_role('checkbox',name='Hagezi - Pro',exact=True).is_checked()
 assert page.get_by_text('Active',exact=True).count();results.append({'test':'Ad blocking + list Apply, status and reload','passed':True})
 visit('settings/mesh');assert not page.get_by_role('textbox',name='Fixed channel').is_visible()
 page.get_by_role('checkbox',name='Enable mesh backhaul',exact=True).check()
 page.get_by_label('Mesh password',exact=True).fill('example-mesh-key');page.get_by_role('textbox',name='Fixed channel',exact=True).fill('6');apply()
 assert rpc('get',{'config':'wireless','section':'c6_mesh'})['values']['mode']=='mesh'
 results.append({'test':'802.11s simulated configuration Apply','passed':True})
 visit('settings/updates');page.get_by_role('button',name='Try simulated update staging',exact=True).click()
 assert page.get_by_text('Demo update staged:',exact=False).count();page.get_by_role('button',name='Cancel staged demo',exact=True).click()
 results.append({'test':'Update staging preview and cancel','passed':True})
 for width in [320,375,390,768,1024,1440]:
  page.set_viewport_size({'width':width,'height':950})
  for path in ['dashboard','settings/wifi','settings/internet','settings/cybersecure','settings/mesh','settings/updates']:
   visit(path)
   assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2'),(width,path,'page overflow')
   if path=='dashboard':
    assert page.locator('.u-dring').evaluate_all('(es)=>es.every(e=>e.scrollWidth<=e.clientWidth+2)'),(width,path,'card clipping')
   if path=='settings/wifi':
    assert page.locator('.u-cp-band').evaluate_all('(es)=>es.every(e=>getComputedStyle(e).overflowX==="auto")')
    if width==390:
     band=page.locator('.u-cp-band').first
     band.evaluate('(e)=>e.scrollLeft=e.scrollWidth')
     assert band.evaluate('(e)=>e.scrollLeft>0')
   if width in [390,1440] and path in ['dashboard','settings/wifi','settings/mesh']:
    page.screenshot(path=str(ROOT/'reports'/('interactive-'+path.replace('/','-')+'-'+str(width)+'.png')),full_page=True)
  results.append({'test':'responsive pages at '+str(width)+'px','passed':True})
 browser.close()
reset()
report={'results':results,'page_errors':errors,'physical_router_access':False}
(ROOT/'reports/interactive-tests.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
assert not errors
