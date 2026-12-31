#!/usr/bin/env python3
"""A settings apply must not swallow a rail click after the success toast."""
import http.client
import json
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8091'
INTERNET = BASE + '/cgi-bin/luci/admin/settings/internet'
DASHBOARD = BASE + '/cgi-bin/luci/admin/dashboard'

def rpc(method, args):
    call = {'jsonrpc': '2.0', 'id': 1, 'method': 'call',
            'params': ['0' * 32, 'uci', method, args]}
    with urlopen(Request(BASE + '/ubus/', data=json.dumps(call).encode()), timeout=10) as r:
        return json.load(r)['result'][1]

def prepare():
    conn = http.client.HTTPConnection('127.0.0.1', 8091, timeout=10)
    conn.request('POST', '/simulator/reset', body=b'')
    response = conn.getresponse()
    assert response.status == 303
    response.read()
    conn.close()
    rpc('set', {'config': 'cortex', 'section': 'setup', 'values': {'done': '1', 'mock_admin_set': '1'}})
    rpc('apply', {})

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for scheme in ('light', 'dark'):
        prepare()
        ctx = browser.new_context(color_scheme=scheme, viewport={'width': 1440, 'height': 950})
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(INTERNET)
        page.get_by_role('button', name='Sign In', exact=True).click()
        panel = page.locator('.c6-dns-profile')
        panel.get_by_role('combobox', name='DNS profile').select_option('adguard')
        context_refreshes = []
        page.on('framenavigated', lambda frame: context_refreshes.append(frame.url) if frame == page.main_frame else None)
        panel.get_by_role('button', name='Apply Changes', exact=True).click()
        page.get_by_text('Changes applied', exact=True).wait_for(timeout=15000)
        assert not context_refreshes, 'Test must click during the success toast, before the automatic reload'
        page.locator('#u-rail').get_by_role('link', name='Dashboard', exact=True).click()
        page.wait_for_url(DASHBOARD, timeout=4500)
        page.locator('#u-rail').get_by_role('link', name='Topology', exact=True).click()
        page.wait_for_url(BASE + '/cgi-bin/luci/admin/topology', timeout=4500)
        dns = next(iter(rpc('get', {'config': 'dhcp', 'type': 'dnsmasq'})['values'].values()))
        assert dns['server'] == ['94.140.14.14', '94.140.15.15']
        assert not errors, errors
        ctx.close()
    print('Rail clicks worked as soon as DNS Apply succeeded, in both themes; DNS stayed saved.')
