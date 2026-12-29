"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    for width,suffix in [(320,'?studio=2'),(390,''),(1280,'?studio=2')]:
        page=browser.new_page(viewport={'width':width,'height':820},has_touch=width<500)
        page.set_default_timeout(6000)
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto('http://127.0.0.1:%s/%s'%(server.server_port,suffix))
        page.evaluate("""()=>{
          window.sent=[];
          navigator.canShare=()=>true;
          navigator.share=async({files})=>{
            const f=files[0];
            const expected=await new Promise(r=>pages[0].c.toBlob(r));
            sent.push([files.length,f.name,f.type,String(new Uint8Array(await f.arrayBuffer()))===String(new Uint8Array(await expected.arrayBuffer()))])
          };
          const c=canvas(400,600),g=c.getContext('2d');
          g.fillStyle='white';g.fillRect(0,0,400,600);
          g.fillStyle='blue';g.fillRect(20,40,120,110);
          add(c,'private-sample.png');show()
        }""")
        page.click('.shareScan')
        page.locator('.shareScan:enabled').wait_for()
        assert page.evaluate('sent')==[[1,'ChapYar-1.png','image/png',True]]
        page.click('article section canvas')
        page.click('#rightView')
        page.click('#shareView')
        page.locator('#shareView:enabled').wait_for()
        assert page.evaluate('sent.length===2 && sent[1][3] && !chooser.open && viewer.scrollWidth<=viewer.clientWidth')
        page.evaluate("()=>{navigator.share=async()=>{throw new DOMException('cancel','AbortError')}}")
        page.click('#shareView')
        page.locator('#shareView:enabled').wait_for()
        assert not page.is_visible('#shareOptions')
        page.evaluate('()=>{navigator.canShare=()=>false}')
        page.click('#shareView')
        page.locator('#downloadScan').wait_for()
        assert not page.is_visible('#retryShare')
        with page.expect_download() as dl:
            page.click('#downloadScan')
        assert dl.value.path().read_bytes().startswith(b'\x89PNG')
        assert not errors,errors
        page.close()
    browser.close()
server.shutdown()
