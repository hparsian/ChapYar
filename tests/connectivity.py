"""Synthetic Pages outage, recovery and offline navigation."""
import http.server
import threading
import shutil
from playwright.sync_api import sync_playwright


class Pages(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.server.down and not self.path.startswith('/sw.js'):
            self.send_error(503)
        else:
            super().do_GET()


with http.server.ThreadingHTTPServer(('127.0.0.1', 0), Pages) as server, sync_playwright() as pw:
    server.down = False
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    base = f'http://127.0.0.1:{server.server_port}/'
    page.goto(base)
    page.wait_for_function('!!navigator.serviceWorker.controller')
    server.down = True
    assert page.goto(base+'index.html?v=test').status == 200
    assert page.evaluate("document.querySelector('header img').naturalWidth > 0")
    assert page.evaluate("fetch('./missing').then(r=>r.status)") == 503
    server.down = False
    page.context.set_offline(True)
    page.goto(base+'?offline')
    page.locator('#offlineNotice').wait_for()
    for width in (320, 390, 1280):
        page.set_viewport_size(dict(width=width, height=800))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not page.is_visible('#size')
    page.emulate_media(media="print")
    assert not page.is_visible("#offlineNotice")
    page.emulate_media(media="screen")
    assert page.is_visible("#offlineNotice")
    page.context.set_offline(False)
    page.locator('#offlineNotice').wait_for(state='hidden')
    browser.close()
    server.shutdown()
