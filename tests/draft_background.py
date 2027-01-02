"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import Error, sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_context(viewport={"width":390,"height":844}).new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    url='http://127.0.0.1:%s/'%server.server_port
    # Simulate a returning user who already dismissed the Android folder prompt.
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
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
    for selector,value in [('.tones input',19),('details input[min="-12"]',2.5)]:
        # Suspend the debounce timer to isolate the visibility handler.
        page.evaluate("""([selector,value])=>{
          const schedule=window.setTimeout
          window.setTimeout=(fn,ms,...args)=>{
            if([90,100,500].includes(ms)){window.deferred=true;return 0}
            return schedule(fn,ms,...args)
          }
          try {
            const slider=document.querySelector(selector)
            slider.value=value
            slider.dispatchEvent(new Event('input'))
          } finally {window.setTimeout=schedule}
          Object.defineProperty(document,'hidden',{value:true,configurable:true})
          document.dispatchEvent(new Event('visibilitychange'))
        }""",[selector,value])
        assert page.evaluate('window.deferred===true')
        page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
        page.reload()
        page.click('#draftRestore')
        page.locator('#thumbs button').nth(1).wait_for()
        assert page.evaluate('pages.length===2 && pages[0].turn===1 && pages[0].light===19')
        if value==2.5:
            assert page.evaluate('pages[0].fine===2.5')
    # Hold an encode, then hide with a newer edit and suspended timers.
    page.evaluate("""()=>{
      const raw=pages[0].src=canvas(220,320)
      raw.getContext("2d").drawImage(pages[0].raw,0,0)
      raw.toBlob=(...args)=>{
        delete raw.toBlob
        document.body.dataset.held='yes'
        window.resumeEncode=()=>raw.toBlob(...args)
      }
      pages[0].contrast=5
      paint(pages[0])
    }""")
    page.wait_for_selector('body[data-held=yes]')
    page.evaluate("""()=>{
      const schedule=window.setTimeout
      window.setTimeout=(fn,ms,...args)=>ms===500?0:schedule(fn,ms,...args)
      pages[0].contrast=27
      paint(pages[0])
      Object.defineProperty(document,'hidden',{value:true,configurable:true})
      document.dispatchEvent(new Event('visibilitychange'))
      resumeEncode()
    }""")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for(timeout=4000)
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(1).wait_for()
    assert page.evaluate('pages[0].contrast===27')
    # Crash only this disposable Chromium renderer during the next encode.
    # A fresh renderer must recover the committed background edit.
    context=page.context
    page.evaluate("""()=>{
      pages[0].light=33
      add(canvas(240,320),'pending')
      pages[2].raw.toBlob=()=>{document.body.dataset.encoding='pending'}
      show()
    }""")
    page.wait_for_selector('body[data-encoding=pending]')
    with page.expect_event('crash',timeout=10000):
        try:
            page.goto("chrome://crash",timeout=5000)
        except Error as exc:
            if "ERR_ABORTED" not in str(exc) and "crash" not in str(exc).lower():
                raise
    page.close()
    recovered=context.new_page()
    recovered.on('pageerror',lambda e: errors.append(str(e)))
    recovered.goto(url)
    recovered.click('#draftRestore')
    recovered.locator('#thumbs button').nth(1).wait_for()
    assert recovered.evaluate("""()=>{
      const pixel=pages[0].raw.getContext('2d').getImageData(30,40,1,1).data
      return pages.length===2 && pages[0].turn===1 && pages[0].light===19 &&
             pixel.join(',')==='0,0,255,255'
    }""")
    assert not errors,errors
    browser.close()
server.shutdown()
