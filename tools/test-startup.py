"""Verify cold links, bounded failure and retry on the isolated static site."""
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
class PreviewHandler(SimpleHTTPRequestHandler):
    fail_next_fixture = False
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *args):
        pass
    def do_GET(self):
        if self.path.split('?')[0] == '/emulator/data/fixtures.json' and type(self).fail_next_fixture:
            type(self).fail_next_fixture = False
            self.send_error(503)
        else:
            super().do_GET()
    def send_error(self, code, message=None, explain=None):
        if code == 404 and self.path.startswith('/emulator/cgi-bin/luci/admin/'):
            data = (ROOT / '404.html').read_bytes()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            super().send_error(code, message, explain)

@contextmanager
def serve():
    with ThreadingHTTPServer(('127.0.0.1', 0), PreviewHandler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f'http://127.0.0.1:{server.server_port}'
        finally:
            server.shutdown()

with serve() as base, sync_playwright() as pw:
    for name in ('chromium','webkit'):
        browser = getattr(pw,name).launch()
        for width in (1440,390):
            ctx = browser.new_context(viewport={'width':width,'height':844})
            page = ctx.new_page()
            page.goto(base + '/emulator/cgi-bin/luci/admin/settings/wifi')
            page.locator('.bf-lab').wait_for(timeout=15000)
            page.wait_for_function("location.pathname.endsWith('/settings/wifi')")
            assert page.locator('select[aria-label="Emulator screens"]').input_value()=='settings/wifi'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
            ctx.close()
        print(name, 'cold Wi-Fi link worked in desktop and phone layouts', flush=True)
        browser.close()
    browser = pw.chromium.launch()
    ctx = browser.new_context()
    page = ctx.new_page()
    PreviewHandler.fail_next_fixture = True
    page.goto(base+'/emulator/')
    page.locator('#startup-help').wait_for(state='visible',timeout=15000)
    page.get_by_role('link',name='Retry simulator',exact=True).click()
    page.locator('.bf-lab').wait_for(timeout=15000)
    print('A temporary fixture outage recovered without clearing browser data.',flush=True)
    browser.close()
