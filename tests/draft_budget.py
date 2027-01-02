"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"),args=["--js-flags=--max-old-space-size=64"])
    page=browser.new_context(viewport={"width":1366,"height":768}).new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    url='http://127.0.0.1:%s/'%server.server_port
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    page.set_default_timeout(30000)
    page.goto(url)
    page.check('#draftOn')
    page.uncheck('#edges')
    page.evaluate("""()=>{
      for(let i=0;i<10;i++){
        const c=canvas(1000,2000),g=c.getContext('2d')
        g.fillStyle='rgb('+(30+i)+',80,100)'
        g.fillRect(0,0,1000,2000)
        g.fillStyle='white'
        g.fillText('رسید '+i,100,100)
        add(c,'receipt'+i)
      }
      show()
    }""")
    saved=page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True)
    saved.wait_for()

    def reopen(touch):
        global page
        context=page.context
        page.close()
        page=context.new_page()
        page.set_viewport_size(dict(width=390 if touch else 1366,height=844))
        context.new_cdp_session(page).send("Emulation.setTouchEmulationEnabled",dict(enabled=touch))
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
        page.goto(url)
        assert page.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        page.wait_for_selector('#draftRestore:enabled')

    def verify(count):
        page.click('#draftRestore')
        page.locator('#thumbs button').nth(count-1).wait_for()
        assert page.evaluate("""n=>pages.length===n && pages.slice(0,10).every((p,i)=>
          p.raw.getContext('2d').getImageData(10,10,1,1).data[0]===30+i)""",count)

    reopen(True)
    verify(10)
    reopen(False)
    verify(10)
    page.evaluate("()=>{add(canvas(1,1),'extra');show()}")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    reopen(True)
    page.evaluate("""()=>{
      const decode=createImageBitmap
      window.calls=0
      window.createImageBitmap=(...args)=>{calls++;return decode(...args)}
    }""")
    page.click('#draftRestore')
    page.wait_for_selector('#draftRestore:enabled')
    assert 'حافظه' in page.inner_text('#draftStatus')
    assert page.evaluate('[calls,pages.length,draftOn.checked]')==[10,0,False]
    reopen(False)
    verify(11)
    assert page.evaluate("pages[10].name==='extra' && pages[10].raw.width===1")
    assert not errors,errors
    browser.close()
server.shutdown()
