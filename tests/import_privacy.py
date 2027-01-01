"""Local-only Chromium test for synthetic file imports and upload detection."""
import http.server
import shutil
import threading
from playwright.sync_api import sync_playwright

marker = 'chapyar-private-fixture-91'
received = []


class Host(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length']))
        received.append(marker.encode() in body)
        self.send_response(204)
        self.end_headers()


def wait_for(expression):
    for _ in range(200):
        if page.evaluate(expression):
            return
        page.wait_for_timeout(100)
    raise AssertionError(expression)


with http.server.ThreadingHTTPServer(('127.0.0.1', 0), Host) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}/'
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    context = browser.new_context(viewport={'width': 390, 'height': 844})
    suspect = []

    def inspect(req):
        if req.method != 'GET' or marker in req.url or (req.url.startswith(("http:", "https:")) and not req.url.startswith(origin)):
            suspect.append(req.method)

    context.on('request', inspect)
    page = context.new_page()
    page.goto(origin)
    wait_for('navigator.serviceWorker.controller !== null')
    for offline in (False, True):
        context.set_offline(offline)
        page.reload()
        page.uncheck('#edges')
        page.evaluate("""async marker=>{
          const c=canvas(320,420), dt=new DataTransfer()
          c.getContext('2d').fillText('رسید ۱۲۳',30,60)
          const blob=await new Promise(resolve=>c.toBlob(resolve))
          dt.items.add(new File([blob],marker+'.png',{type:'image/png'}))
          dt.items.add(new File([makePDF([{c}])],marker+'.pdf',{type:'application/pdf'}))
          const input=document.querySelector('#files')
          input.files=dt.files
          input.dispatchEvent(new Event('change'))
        }""", marker)
        wait_for('pages.length===2 && !busy')
        assert not suspect and not received, (suspect, received)
    context.set_offline(False)
    # Exercise a real browser multipart request without a controlling worker.
    # Only the loopback fixture receives the synthetic PDF marker.
    probe = browser.new_context(service_workers='block')
    client = probe.new_page()
    client.goto(origin)
    assert client.evaluate("navigator.serviceWorker.controller === null")
    status = client.evaluate("""async marker=>{
      const form = new FormData()
      form.append('files',new File([marker],'fixture.pdf',{type:'application/pdf'}))
      return (await fetch('./receive',{method:'POST',body:form,redirect:'error'})).status
    }""", marker)
    assert status == 204 and received == [True]
    browser.close()
