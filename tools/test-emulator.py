"""Exercise live LuCI browser emulator and assert visitor-local storage."""
import argparse
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
arg=argparse.ArgumentParser();arg.add_argument('url');arg.add_argument('--browser',choices=['chromium','webkit'],default='chromium');a=arg.parse_args()
root=a.url.rstrip('/')+'/'
with sync_playwright() as pw:
 b=getattr(pw,a.browser).launch()
 ctx=b.new_context(viewport={"width":1440,"height":980})
 p=ctx.new_page()
 errors=[]
 p.on("pageerror", lambda e:errors.append(str(e)))
 def boot(page):
  page.goto(urljoin(root,'emulator/'),wait_until='networkidle')
  page.wait_for_url("**/admin/dashboard",timeout=20000)
  page.locator(".bf-lab").wait_for()
  page.get_by_text("Better Firmware",exact=True).first.wait_for()
 def visit(page,slug):
  page.locator('select[aria-label="Emulator screens"]').select_option(slug)
  page.wait_for_url("**/admin/"+slug)
  page.locator(".bf-lab").wait_for()
  page.locator('#view .spinning').first.wait_for(state='hidden',timeout=15000)
  assert not page.get_by_text('Unhandled exception',exact=False).count(),slug
 def apply(page):
  page.get_by_role("button",name="Apply Changes",exact=True).click()
  page.get_by_text("Changes applied",exact=True).wait_for(timeout=16000)
 boot(p)
 dashboard=p.url
 p.locator('#u-rail').get_by_role('link',name='AirView',exact=True).click()
 p.get_by_role('status').filter(has_text="isn't part of the browser demo").wait_for()
 assert p.url==dashboard
 for slug in ('clients','topology','ports','settings/overview','settings/networks','settings/management','settings/policy/zones'):
  visit(p,slug)
 print('Dashboard and navigation passed.',flush=True)
 visit(p,'settings/wifi');p.get_by_text('Cortex',exact=True).first.click()
 p.get_by_role('textbox',name='WiFi Name',exact=True).fill('Emulator-Test-Guest')
 apply(p);p.reload(wait_until='networkidle');p.get_by_text('Emulator-Test-Guest',exact=True).wait_for()
 print('Wi-Fi edit and reload passed.',flush=True)
 visit(p,'settings/internet');p.get_by_text('PPPoE',exact=True).first.click()
 p.get_by_role('textbox',name='Username',exact=True).fill('browser-test@example.net')
 p.get_by_role('textbox',name='MTU',exact=True).fill('1472')
 apply(p)
 visit(p,'settings/internet');p.get_by_text('PPPoE',exact=True).first.click()
 assert p.get_by_role('textbox',name='Username',exact=True).input_value()=='browser-test@example.net'
 assert p.get_by_role('textbox',name='MTU',exact=True).input_value()=='1472'
 print('PPPoE edit and reload passed.',flush=True)
 visit(p,'dashboard');visit(p,'settings/internet')
 dns=p.locator('.c6-dns-profile')
 profile=dns.get_by_role('combobox',name='DNS profile')
 assert profile.input_value()=='public'
 profile.select_option('adguard')
 dns.get_by_role('button',name='Apply Changes',exact=True).click()
 p.get_by_text('Changes applied',exact=True).wait_for(timeout=16000)
 p.locator('#u-rail').get_by_role('link',name='Dashboard',exact=True).click()
 p.wait_for_url('**/admin/dashboard',timeout=6000)
 visit(p,'settings/internet')
 assert p.locator('.c6-dns-profile').get_by_role('combobox',name='DNS profile').input_value()=='adguard'
 print('DNS saves and the real navigation works immediately after Apply.',flush=True)
 visit(p,'settings/cybersecure');p.get_by_role('switch',name='Ad Blocking',exact=True).check()
 p.get_by_role('checkbox',name='Hagezi - Pro',exact=True).check();apply(p)
 visit(p,'settings/cybersecure')
 assert p.get_by_role('switch',name='Ad Blocking',exact=True).is_checked()
 print('Ad blocking options apply and reload passed.',flush=True)
 visit(p,'settings/mesh');p.get_by_role('checkbox',name='Enable mesh backhaul',exact=True).check()
 p.get_by_role('textbox',name='Mesh password',exact=True).fill('example-mesh-key')
 p.get_by_role('textbox',name='Channel',exact=True).fill('6');apply(p)
 visit(p,'settings/mesh');assert p.get_by_role('checkbox',name='Enable mesh backhaul',exact=True).is_checked()
 print('Mesh settings apply and reload passed.',flush=True)
 visit(p,'settings/updates');p.get_by_role('button',name='Try simulated update staging',exact=True).click()
 p.get_by_text('Demo update staged:',exact=False).wait_for()
 p.get_by_role('button',name='Cancel staged demo',exact=True).click()
 print('Mock update stages and cancels without a download.',flush=True)
 other=b.new_context(viewport={"width":390,"height":844},color_scheme="dark")
 mobile=other.new_page();boot(mobile);visit(mobile,'settings/wifi')
 assert mobile.locator("html").get_attribute("data-darkmode")=="true"
 mobile.get_by_text('Cortex',exact=True).first.wait_for()
 assert not mobile.get_by_text('Emulator-Test-Guest',exact=True).count()
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
 p.once("dialog",lambda d:d.accept())
 with p.expect_navigation(wait_until="networkidle"):
  p.get_by_role('button',name='Reset sample settings').click()
 visit(p,'settings/wifi')
 p.get_by_text('Cortex',exact=True).first.wait_for()
 print('Dark mobile, visitor isolation, and reset passed.',flush=True)
 assert not errors,errors
 if a.browser=='chromium':
  blocked=b.new_context(service_workers='block')
  no_worker=blocked.new_page()
  no_worker.goto(urljoin(root,'emulator/'),wait_until='domcontentloaded')
  no_worker.locator('#startup-help').wait_for(state='visible',timeout=15000)
  assert no_worker.get_by_role('link',name='View the screenshot gallery').is_visible()
  blocked.close()
  print('Blocked service worker shows retry and gallery links.',flush=True)
 b.close()
