#!/usr/bin/env python3
"""First-run browser tests against a dedicated synthetic loopback preview."""
import http.client
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

PORT = int(os.environ.get('C6_PREVIEW_PORT', '8090'))
BASE = f'http://127.0.0.1:{PORT}'
ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = BASE + '/cgi-bin/luci/admin/dashboard'

def rpc(obj, method, args=None):
    call = {'jsonrpc': '2.0', 'id': 1, 'method': 'call',
            'params': ['0' * 32, obj, method, args or {}]}
    with urlopen(Request(BASE + '/ubus/', data=json.dumps(call).encode()), timeout=10) as r:
        return json.load(r)['result'][1]

def reset():
    conn = http.client.HTTPConnection('127.0.0.1', PORT, timeout=10)
    conn.request('POST', '/simulator/reset', body=b'')
    response = conn.getresponse()
    assert response.status == 303
    response.read()
    conn.close()
    assert rpc('cortex.setup', 'status') == {'done': False, 'password_set': False}

def finish(page):
    page.get_by_role('button', name='Apply and finish').click()
    checked = page.get_by_role('button', name='Apply checked', exact=True)
    try:
        checked.wait_for(timeout=1200)
    except Exception:
        pass
    else:
        checked.click()
    page.get_by_role('heading', name='Setup saved').wait_for(timeout=20000)
    assert rpc('cortex.setup', 'status') == {'done': True, 'password_set': True}
    page.get_by_role('link', name='Open dashboard').click()
    page.wait_for_url(DASHBOARD)
    page.reload(wait_until='networkidle')
    assert page.url == DASHBOARD

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    errors = []
    for mode, width in [('light', 1440), ('dark', 390)]:
        reset()
        zone_id, cc, posix = ('Asia/Kolkata', 'IN', 'IST-5:30') if mode == 'light' else (
            'America/Los_Angeles', 'US', 'PST8PDT,M3.2.0,M11.1.0')
        context = browser.new_context(color_scheme=mode, timezone_id=zone_id, viewport={'width': width, 'height': 900})
        context.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        page = context.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(DASHBOARD)
        sign_in = page.get_by_role('button', name='Sign In', exact=True)
        assert sign_in.bounding_box()['height'] >= 52
        sign_in.click()
        page.get_by_role('heading', name='Secure your router').wait_for(timeout=20000)
        assert page.url.endswith('/admin/setup')
        page.get_by_label('New administrator password', exact=True).fill('example-admin-pass')
        page.get_by_label('Confirm administrator password', exact=True).fill('mismatched-pass')
        page.get_by_role('button', name='Set password and continue').click()
        page.get_by_text('The passwords do not match.').wait_for()
        assert not rpc('cortex.setup', 'status')['password_set']
        page.get_by_label('Confirm administrator password', exact=True).fill('example-admin-pass')
        page.get_by_role('button', name='Set password and continue').click()
        page.get_by_role('heading', name='Set your region and time').wait_for()
        page.reload(wait_until='networkidle')
        page.get_by_role('heading', name='Set your region and time').wait_for()
        region = page.get_by_role('combobox', name='Country or region')
        time_zone = page.get_by_role('combobox', name='Time zone', exact=True)
        assert region.input_value() == cc, (cc, region.input_value())
        assert time_zone.input_value() == zone_id, (zone_id, time_zone.input_value())
        if mode == 'light':
            region.select_option('US')
            # A multi-zone country doesn't get an arbitrary default when
            # the browser is reporting the time zone of a different country.
            assert time_zone.input_value() == ''
            page.get_by_role('button', name='Continue', exact=True).click()
            page.get_by_text('Select your time zone.', exact=True).wait_for()
            time_zone.select_option('America/New_York')
            assert time_zone.input_value() == 'America/New_York'
            region.select_option('IN')
            assert time_zone.input_value() == zone_id
        page.screenshot(path=str(ROOT / 'reports' / f'setup-location-{mode}.png'))
        page.get_by_role('button', name='Continue', exact=True).click()
        page.get_by_role('heading', name='Connect to your provider').wait_for()
        proto = 'pppoe' if mode == 'light' else 'dhcp'
        page.get_by_role('combobox', name='Internet connection type').select_option(proto)
        if proto == 'pppoe':
            page.get_by_role('button', name='Continue', exact=True).click()
            page.get_by_text('Enter the username from your provider.').wait_for()
            page.get_by_role('textbox', name='PPPoE username').fill('lab@example.invalid')
            page.get_by_label('PPPoE password').fill('example-isp-pass')
            page.get_by_role('textbox', name='WAN MAC address (optional)').fill('01:00:00:00:00:01')
            page.get_by_role('button', name='Continue', exact=True).click()
            page.get_by_text('Enter a valid unicast MAC address, or leave it blank.').wait_for()
            page.get_by_role('textbox', name='WAN MAC address (optional)').fill('02:00:00:00:00:01')
            mtu = page.get_by_role('textbox', name='PPPoE MTU (optional)', exact=True)
            mtu.wait_for(timeout=8000)
            assert mtu.input_value() == ''
            mtu.fill('1493')
            page.get_by_role('button', name='Continue', exact=True).click()
            page.get_by_text('Enter a whole number from 1280 to 1492, or leave it blank.').wait_for()
            mtu.fill('1480')
        for size in (320, 375, 390, 768, 1024, 1440):
            page.set_viewport_size({'width': size, 'height': 900})
            assert page.evaluate('document.documentElement.scrollWidth') <= size + 1, (mode, size)
        page.set_viewport_size({'width': width, 'height': 900})
        assert not page.get_by_text('null', exact=True).count()
        # Capture the clean PPPoE form, not a validation error.
        assert not page.locator('.u-invalid:visible').count()
        if proto == 'dhcp':
            page.get_by_role('combobox', name='Internet connection type').select_option('pppoe')
        page.screenshot(path=str(ROOT / 'reports' / f'setup-{mode}.png'))
        page.get_by_role('combobox', name='Internet connection type').select_option(proto)
        page.get_by_role('button', name='Continue', exact=True).click()
        page.get_by_role('heading', name='Create your Wi-Fi network').wait_for()
        if proto == 'pppoe':
            page.get_by_role('checkbox', name='Set up Wi-Fi now').check()
            page.get_by_role('button', name='Continue', exact=True).click()
            page.get_by_text('Enter a WiFi name of 1–32 bytes.').wait_for()
            page.get_by_role('textbox', name='Wi-Fi name').fill('C6 Setup Test')
            page.get_by_label('Wi-Fi password').fill('example-wifi-pass')
        page.get_by_role('button', name='Continue', exact=True).click()
        page.get_by_role('heading', name='Review and finish').wait_for()
        for size in (320, 375, 390, 768, 1024, 1440):
            page.set_viewport_size({'width': size, 'height': 900})
            back = page.get_by_role('button', name='Back', exact=True).bounding_box()
            primary = page.get_by_role('button', name='Apply and finish', exact=True).bounding_box()
            assert min(back['height'], primary['height']) >= 46, (mode, size, back, primary)
            gap = max(primary['x'] - back['x'] - back['width'],
                      primary['y'] - back['y'] - back['height'])
            assert gap >= 15.5, (mode, size, gap)
            assert page.evaluate('document.documentElement.scrollWidth') <= size + 1, (mode, size)
        page.set_viewport_size({'width': width, 'height': 900})
        page.screenshot(path=str(ROOT / 'reports' / f'setup-review-{mode}.png'))
        for secret in ('example-admin-pass', 'example-isp-pass', 'example-wifi-pass', '02:00:00:00:00:01'):
            assert secret not in page.locator('body').inner_text()
        finish(page)
        wan = rpc('uci', 'get', {'config': 'network', 'section': 'wan'})['values']
        radios = rpc('uci', 'get', {'config': 'wireless'})['values']
        system = next(iter(rpc('uci', 'get', {'config': 'system', 'type': 'system'})['values'].values()))
        assert system['zonename'] == zone_id and system['timezone'] == posix, system
        ntp = rpc('uci', 'get', {'config': 'system', 'section': 'ntp'})['values']
        assert ntp['enabled'] == '1' and 'time.cloudflare.com' in ntp['server']
        assert wan['device'] == 'wan' and wan['proto'] == proto
        if proto == 'pppoe':
            assert wan['mtu'] == '1480'
            assert wan['username'] == 'lab@example.invalid' and wan['password'] == 'example-isp-pass'
            devices = rpc('uci', 'get', {'config': 'network', 'type': 'device'})['values']
            assert [d['macaddr'] for d in devices.values() if d.get('name') == 'wan'] == ['02:00:00:00:00:01']
            for n in range(2):
                assert radios[f'default_radio{n}']['ssid'] == 'C6 Setup Test'
                assert radios[f'default_radio{n}']['encryption'] == 'psk2'
                assert radios[f'radio{n}']['country'] == 'IN'
            assert radios['guest_radio1']['ssid'] == 'Cortex Guest'
        else:
            assert 'username' not in wan and 'password' not in wan and 'mtu' not in wan
            assert radios['radio0']['disabled'] == '1'
        state_file = 'setup-simulator-state.json' if PORT == 8090 else f'setup-simulator-state-{PORT}.json'
        assert 'example-admin-pass' not in (ROOT / '.local' / state_file).read_text()
        context.close()
    assert not errors, errors
    reset()
    print('First-run region, local time zone, NTP defaults, PPPoE/MAC/Wi-Fi, and DHCP/keep-Wi-Fi passed in the Mac simulator, using dummy credentials.')
