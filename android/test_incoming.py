"""Run from the extracted APK assets directory using Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page(viewport={"width":390,"height":844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    url='http://127.0.0.1:%s/'%server.server_port
    page.add_init_script("""window.pending=true;window.ChapYarDevice={
        hasIncoming:()=>window.pending,dismissIncoming:()=>window.pending=false
    }""")
    page.goto(url)
    page.set_default_timeout(10000)
    assert not page.is_visible('#pdfBrowser')
    page.evaluate('chapIncoming();chapIncoming()')
    page.click('#incomingShare button:last-of-type')
    assert not page.evaluate('window.pending')
    page.evaluate("""()=>{
      const c=canvas(240,320),g=c.getContext('2d')
      g.fillStyle='white';g.fillRect(0,0,240,320)
      add(c,'original');show();window.firstPage=pages[0]
      window.sample=makePDF([{c}])
    }""")
    pdf=bytes(page.evaluate('async()=>Array.from(new Uint8Array(await sample.arrayBuffer()))'))
    png=page.screenshot()
    for files,count in [([dict(name=f'{i}.png',mimeType='image/png',buffer=png) for i in range(2)],3),
                        ([dict(name='test.pdf',mimeType='application/pdf',buffer=pdf)],4)]:
        page.evaluate('window.pending=true;chapIncoming()')
        with page.expect_file_chooser() as picker:
            page.click('#incomingShare button:first-of-type')
        assert picker.value.is_multiple()
        assert picker.value.element.get_attribute('accept')=='application/x-chapyar-incoming'
        page.evaluate('window.pending=false')
        picker.value.set_files(files)
        page.locator('#thumbs button').nth(count-1).wait_for()
        page.wait_for_selector('#loadPanel',state='hidden')
        assert page.evaluate('pages[0]===firstPage && pages.length')==count
    assert not errors,errors
    browser.close()
server.shutdown()
