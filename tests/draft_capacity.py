"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_context(viewport={"width":390,"height":844}).new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    url='http://127.0.0.1:%s/'%server.server_port
    page.goto(url)
    page.set_default_timeout(12000)
    page.wait_for_selector('#draftOn:enabled')
    assert not page.is_checked('#draftOn')
    page.check('#draftOn')
    page.evaluate("""()=>{
      const c=canvas(220,320),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,220,320);g.fillStyle='blue';g.fillRect(20,30,50,50);
      add(c,'sample');add(c,'two');pages[0].turn=1;pages[0].light=8;paint(pages[0]);show()
    }""")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    page.reload()
    page.wait_for_selector('#draftRestore')
    # Simulate oversized decoded dimensions without actually allocating 256 MB.
    page.evaluate("""()=>{
      const original=createImageBitmap, make=canvas
      window.large=window.closedImages=0
      window.createImageBitmap=async blob=>{
        const bitmap=await original(blob)
        return {width:8001,height:8000,close(){bitmap.close();closedImages++}}
      }
      canvas=(w,h)=>{
        if(w===8001){large++;throw Error('oversized allocation')}
        return make(w,h)
      }
    }""")
    page.click('#draftRestore')
    page.wait_for_selector('#draftRestore:enabled')
    counts=page.evaluate('[large,closedImages,pages.length,draftOn.checked]')
    print(counts)
    assert counts==[0,1,0,False]
    assert 'حافظه' in page.inner_text('#draftStatus')
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(1).wait_for()
    assert page.evaluate('pages.length===2') and not errors,errors
    browser.close()
server.shutdown()
