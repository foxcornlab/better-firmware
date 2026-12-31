#!/usr/bin/env python3
"""Headless development tests against the localhost-only simulator."""
from pathlib import Path
from urllib.parse import urlsplit
import json,time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8089/cgi-bin/luci/admin/'
PAGES=['dashboard','clients','topology','ports','settings/overview','settings/internet','settings/wifi','settings/networks','settings/cybersecure','settings/updates','settings/management','settings/policy/zones']
results=[];errors=[];blocked=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 ctx=browser.new_context(viewport={'width':1440,'height':1000},color_scheme='light')
 def guard(route):
  host=urlsplit(route.request.url).hostname
  if host and host!='127.0.0.1':blocked.append(host);route.abort()
  else:route.continue_()
 ctx.route('**/*',guard)
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append({'page':page.url,'error':str(e)}))
 for path in PAGES:
  page.goto(BASE+path,wait_until='networkidle')
  if page.get_by_role('button',name='Sign In',exact=True).count():
   page.get_by_role('button',name='Sign In',exact=True).click();page.wait_for_load_state('networkidle')
  page.locator('#view').wait_for(timeout=20000)
  page.wait_for_timeout(800)
  text=page.locator('body').inner_text()
  fatal=any(s in text for s in ['Unhandled exception','Cannot read properties','ReferenceError','Loading view…'])
  results.append({'page':path,'loaded':not fatal,'title':page.title(),'phone_menu':page.locator('#u-side').get_by_role('link',name='Phone',exact=True).count() if page.locator('#u-side').count() else 0})
  if path=='dashboard':
   tag=json.loads((ROOT/'port/ota/version.json').read_text())['tag']
   badge=page.locator('.u-dfw')
   results.append({'test':'bundled firmware version','loaded':badge.count()==1 and badge.inner_text()==tag and badge.get_attribute('href').endswith('/admin/settings/updates')})
  if path in ['dashboard','settings/wifi','settings/cybersecure','settings/internet']:
   page.screenshot(path=str(ROOT/'reports'/('preview-'+path.replace('/','-')+'.png')),full_page=True)
  if path=='settings/internet' and not fatal:
   page.get_by_text('PPPoE',exact=True).first.click()
   page.get_by_role('textbox',name='Username',exact=True).wait_for(timeout=10000)
   results.append({'test':'PPPoE editor','loaded':page.get_by_role('textbox',name='MTU',exact=True).input_value()=='1480'})
  if path=='settings/cybersecure':
   results.append({'test':'ad blocking included','loaded': 'not installed' not in text and 'Ad Blocking' in text})
 # Real Cortex responsive layout, using the same synthetic data.
 page.goto(BASE+'dashboard',wait_until='networkidle');page.wait_for_timeout(500)
 page.emulate_media(color_scheme='dark')
 page.screenshot(path=str(ROOT/'reports/preview-dashboard-dark.png'),full_page=True)
 page.set_viewport_size({'width':412,'height':915});page.wait_for_timeout(400)
 page.screenshot(path=str(ROOT/'reports/preview-mobile.png'),full_page=True)
 results.append({'test':'mobile overflow','loaded':page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2')})
 browser.close()
report={'results':results,'page_errors':errors,'blocked_external_hosts':sorted(set(blocked)),'scope':'Actual Cortex/LuCI views in a disposable OpenWrt x86 userspace container; synthetic telemetry, no physical-router access.'}
(ROOT/'reports/preview-tests.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if not errors and all(r['loaded'] and not r.get('phone_menu') for r in results) else 1)
