#!/usr/bin/env python3
"""Check Mesh disabled/enabled panels in an isolated local UI fixture."""
import http.client
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

PORT = int(os.environ.get('C6_PREVIEW_PORT', '8091'))
BASE = f'http://127.0.0.1:{PORT}'
ROOT = Path(__file__).resolve().parents[1]

def rpc(method, args):
    data = {'jsonrpc': '2.0', 'id': 1, 'method': 'call',
            'params': ['0' * 32, 'uci', method, args]}
    with urlopen(Request(BASE + '/ubus/', data=json.dumps(data).encode()), timeout=10) as r:
        return json.load(r)['result'][1]

def reset():
    assert PORT == 8091, 'Use the isolated test instance, not the owner’s simulator.'
    conn = http.client.HTTPConnection('127.0.0.1', PORT, timeout=10)
    conn.request('POST', '/simulator/reset', body=b'')
    response = conn.getresponse()
    assert response.status == 303
    response.read()
    conn.close()
    rpc('set', {'config': 'cortex', 'section': 'setup',
                'values': {'done': '1', 'mock_admin_set': '1'}})
    rpc('apply', {})

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for mode, size in [('light', 1440), ('dark', 390)]:
        reset()
        context = browser.new_context(color_scheme=mode, viewport={'width': size, 'height': 950})
        context.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(BASE + '/cgi-bin/luci/admin/settings/mesh')
        page.get_by_role('button', name='Sign In', exact=True).click()
        toggle = page.get_by_role('checkbox', name='Enable mesh backhaul')
        toggle.wait_for()
        channel = page.get_by_role('textbox', name='Fixed channel')
        notes = page.get_by_text('Wiring and DHCP notes')
        assert not toggle.is_checked() and not channel.is_visible()
        assert page.locator('.c6-mesh-page .u-sinfo:visible').count() == 1
        assert not page.get_by_text('This backhaul joins LAN.', exact=False).is_visible()
        notes.click()
        assert page.get_by_text('This backhaul joins LAN.', exact=False).is_visible()
        notes.click()
        toggle.check()
        channel.wait_for()
        page.get_by_role('textbox', name='Mesh ID', exact=True).fill('Example Backhaul')
        page.get_by_label('Mesh password', exact=True).fill('example-mesh-pass')
        channel.fill('6')
        apply = page.get_by_role('button', name='Apply Changes', exact=True)
        for width in (320, 375, 390, 768, 1024, 1440):
            page.set_viewport_size({'width': width, 'height': 950})
            # The shared Cortex frame animates its sidebar margin when
            # crossing the phone breakpoint. Measure settled geometry.
            page.wait_for_function("document.documentElement.scrollWidth <= innerWidth + 1", timeout=2500)
            field, button = channel.bounding_box(), apply.bounding_box()
            assert field['y'] + field['height'] < button['y'], (mode, width, field, button)
            assert button['height'] >= 44
            if width <= 768:
                nav = page.locator('.u-setbar').bounding_box()
                title = page.get_by_text('OpenWrt Mesh', exact=True).bounding_box()
                assert nav and title['y'] >= nav['y'] + nav['height'], (mode, width, nav, title)
            assert page.evaluate('document.documentElement.scrollWidth') <= width + 1, (mode, width)
        for shot_name, shot_width in [('desktop', 1440), ('phone', 390)]:
            page.set_viewport_size({'width': shot_width, 'height': 950})
            page.locator('#u-side').wait_for(state='hidden' if shot_width <= 768 else 'visible')
            page.locator('label').filter(has_text='Connect compatible').first.scroll_into_view_if_needed()
            page.screenshot(path=str(ROOT / 'reports' / f'mesh-{mode}-{shot_name}.png'), full_page=True)
        page.set_viewport_size({'width': size, 'height': 950})
        with page.expect_response(lambda r: '/admin/uci/apply_' in r.url and r.status in (200,204)):
            apply.click()
        page.get_by_text('Changes applied', exact=True).wait_for(timeout=20000)
        req = {'config': 'wireless', 'section': 'c6_mesh'}
        assert rpc('get', req)['values']['mesh_id'] == 'Example Backhaul'
        page.reload(wait_until='networkidle')
        assert toggle.is_checked()
        toggle.uncheck()
        assert not channel.is_visible()
        with page.expect_response(lambda r: '/admin/uci/apply_' in r.url and r.status in (200,204)):
            apply.click()
        page.get_by_text('Changes applied', exact=True).wait_for(timeout=20000)
        assert rpc('get', req)['values']['disabled'] == '1'
        assert rpc('get', req)['values']['mesh_id'] == 'Example Backhaul'
        assert rpc('get', {'config': 'wireless', 'section': 'radio0'})['values']['channel'] == '6'
        assert not errors, errors
        context.close()
    reset()
    print('Mesh: one warning, conditional fields, no clipping at six widths, apply and disable passed in both themes.')
