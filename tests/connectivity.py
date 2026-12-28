"""Synthetic Pages outage, recovery and offline navigation."""
import http.server
import threading
import re
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright


class Pages(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/' and self.server.stale:
            self.send_response(200)
            self.send_header('Cache-Control','max-age=600')
            self.end_headers()
            self.wfile.write('<html data-release="29">۲۹</html>'.encode())
            return
        if self.server.down and not self.path.startswith('/sw.js'):
            self.send_error(503)
        else:
            super().do_GET()


with http.server.ThreadingHTTPServer(('127.0.0.1', 0), Pages) as server, sync_playwright() as pw:
    server.stale = False
    server.down = False
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    base = f'http://127.0.0.1:{server.server_port}/'
    release = re.search(r'data-release="(\d+)"', Path('index.html').read_text()).group(1)
    server.stale = True
    page.goto(base)
    assert page.get_attribute('html','data-release')=='29'
    page.goto(base+'?v='+release)
    page.evaluate('() => navigator.serviceWorker.controller ? true : new Promise(resolve => navigator.serviceWorker.addEventListener("controllerchange", () => resolve(true), {once:true}))')
    page.goto(base)
    assert page.get_attribute('html','data-release')==release
    server.down = True
    assert page.goto(base+'index.html?v=test').status == 200
    assert page.evaluate("document.querySelector('header img').naturalWidth > 0")
    assert page.evaluate("fetch('./missing').then(r=>r.status)") == 503
    server.down = False
    page.context.set_offline(True)
    page.goto(base+'?v=29')
    assert page.get_attribute('html','data-release')==release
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
