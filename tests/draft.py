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
    page.wait_for_function('() => !!navigator.serviceWorker.controller', timeout=12000)
    page.context.set_offline(True)
    # Close a second tab while the new page is still being encoded.
    # The last committed snapshot must remain intact, including its pixels.
    interrupted=page.context.new_page()
    interrupted.on('pageerror',lambda e: errors.append(str(e)))
    interrupted.goto(url)
    interrupted.click('#draftRestore')
    interrupted.locator('#thumbs button').nth(1).wait_for()
    interrupted.evaluate("""()=>{
      const next=canvas(240,320)
      pages[0].light=31
      add(next,'unfinished')
      pages[2].raw.toBlob=()=>{document.body.dataset.encoding='paused'}
      show()
    }""")
    interrupted.wait_for_selector('body[data-encoding=paused]',timeout=12000)
    assert interrupted.evaluate('pages.length===3')
    interrupted.close()
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(1).wait_for()
    assert page.evaluate('pages.length===2 && pages[0].turn===1 && pages[0].light===8 && pages[0].raw.getContext("2d").getImageData(30,40,1,1).data[0]===0')
    other=page.context.new_page()
    other.goto(page.url)
    other.click('#draftRestore')
    other.locator('#thumbs button').nth(1).wait_for()
    page.evaluate('pages[0].light=13;paint(pages[0]);show()')
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    other.evaluate('pages[0].light=17;paint(pages[0]);show()')
    other.get_by_text('پیش‌نویس در صفحهٔ دیگری',exact=False).wait_for(timeout=6000)
    other.close()
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(1).wait_for()
    assert page.evaluate('pages[0].light===13')
    # Aborting a write must preserve both the previous snapshot and live edits.
    for sync_failure in (False, True):
        page.evaluate("""syncFailure=>{
          const put=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(...args){
            if(this.name==='work'){
              if(syncFailure)throw new DOMException('full','QuotaExceededError')
              this.transaction.abort();return
            }
            return put.apply(this,args)
          };
          pages[0].light=27;paint(pages[0]);show()
        }""",sync_failure)
        page.get_by_text('ذخیره نشد. پیش از خروج',exact=False).wait_for()
        assert not page.is_checked('#draftOn') and page.evaluate('pages[0].light===27')
        page.reload()
        page.click('#draftRestore')
        page.locator('#thumbs button').nth(1).wait_for()
        assert page.evaluate('pages[0].light===13')
    page.uncheck('#draftOn')
    # Another window deletes the draft while the first bitmap is decoding.
    stale=page.context.new_page()
    stale.goto(page.url)
    stale.evaluate("""()=>{
      const decode=window.createImageBitmap
      window.createImageBitmap=async (...args)=>{
        window.createImageBitmap=decode
        await new Promise(resolve=>{window.resumeDecode=resolve;document.body.dataset.paused='1'})
        return decode(...args)
      }
    }""")
    stale.click('#draftRestore')
    stale.wait_for_selector('body[data-paused]')
    page.once('dialog',lambda d:d.accept())
    page.click('#draftDelete')
    page.wait_for_selector('#draftDelete',state='hidden')
    stale.evaluate('resumeDecode()')
    stale.wait_for_selector('#draftOn:enabled')
    assert stale.evaluate('pages.length===0 && !draftOn.checked && draftRestore.hidden')
    stale.close()
    page.reload()
    page.wait_for_selector('#draftOn:enabled')
    assert not page.is_visible('#draftRestore') and not errors,errors
    browser.close()
server.shutdown()
