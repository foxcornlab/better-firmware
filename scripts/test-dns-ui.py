#!/usr/bin/env python3
"""DNS choice, validation and persistence in the isolated Mac simulator."""
import http.client
import json
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

PORT = 8091
BASE = f'http://127.0.0.1:{PORT}'
ROOT = Path(__file__).resolve().parents[1]
INTERNET = BASE + '/cgi-bin/luci/admin/settings/internet'

def rpc(method, args):
    data = {'jsonrpc': '2.0', 'id': 1, 'method': 'call',
            'params': ['0' * 32, 'uci', method, args]}
    with urlopen(Request(BASE + '/ubus/', data=json.dumps(data).encode()), timeout=10) as r:
        return json.load(r)['result'][1]

def reset():
    conn = http.client.HTTPConnection('127.0.0.1', PORT, timeout=10)
    conn.request('POST', '/simulator/reset', body=b'')
    response = conn.getresponse()
    assert response.status == 303
    response.read()
    conn.close()
    rpc('set', {'config': 'cortex', 'section': 'setup', 'values': {'done': '1', 'mock_admin_set': '1'}})
    dns = next(iter(rpc('get', {'config': 'dhcp', 'type': 'dnsmasq'})['values'].values()))
    assert dns['server'] == ['1.1.1.1', '8.8.8.8']
    sid = {'config': 'dhcp', 'section': dns['.name']}
    rpc('set', dict(sid, values={'server': ['/lab.invalid/192.0.2.15', *dns['server']]}))
    rpc('apply', {})
    return sid

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for mode, width in [('light', 1440), ('dark', 390)]:
        sid = reset()
        context = browser.new_context(color_scheme=mode, viewport={'width': width, 'height': 950})
        context.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(INTERNET)
        page.get_by_role('button', name='Sign In', exact=True).click()
        card = page.locator('.c6-dns-profile')
        profile = card.get_by_role('combobox', name='DNS profile')
        profile.wait_for()
        apply = card.get_by_role('button', name='Apply Changes', exact=True)

        def save(selected, expected):
            with page.expect_event('domcontentloaded', timeout=25000):
                with page.expect_response(lambda r: '/admin/uci/apply_' in r.url and r.status in (200, 204)):
                    apply.click()
            dns = rpc('get', sid)['values']
            assert dns['server'] == ['/lab.invalid/192.0.2.15', *expected]
            if expected:
                assert dns['noresolv'] == dns['strictorder'] == '1'
            else:
                assert 'noresolv' not in dns and 'strictorder' not in dns
            profile.wait_for()
            assert profile.input_value() == selected

        assert profile.input_value() == 'public'
        profile.select_option('adguard')
        save('adguard', ['94.140.14.14', '94.140.15.15'])
        profile.select_option('custom')
        primary = card.get_by_role('textbox', name='Primary DNS server', exact=True)
        alternate = card.get_by_role('textbox', name='Alternate DNS server (optional)', exact=True)
        primary.fill('not-an-ip')
        apply.click()
        card.get_by_text('Enter a valid IPv4 or IPv6 address.', exact=True).wait_for()
        assert rpc('get', sid)['values']['server'][-2:] == ['94.140.14.14', '94.140.15.15']
        primary.fill('2001:db8::53')
        alternate.fill('192.0.2.53')
        save('custom', ['2001:db8::53', '192.0.2.53'])
        profile.select_option('automatic')
        save('automatic', [])
        profile.select_option('public')
        save('public', ['1.1.1.1', '8.8.8.8'])
        page.wait_for_load_state('networkidle')
        card.scroll_into_view_if_needed()
        # The Internet view can replace its cards when a status update arrives.
        # Capture the viewport around the resolver instead of holding a DOM handle.
        viewport = card.bounding_box()
        assert viewport and viewport['width'] <= width
        page.screenshot(path=str(ROOT / 'reports' / f'dns-{mode}.png'))
        assert not errors, errors
        context.close()
    print('DNS UI: public, AdGuard, custom, automatic, invalid input, apply/reload and scoped-forwarding preservation passed.')
