"""Restart a disposable Chromium profile after a browser process crash."""
import http.server
from contextlib import ExitStack
import shutil
import tempfile
import threading

import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright


def stop(proc):
    if proc.poll() is None:
        proc.kill()
        proc.wait(timeout=10)


def launch():
    port = Path(profile, "DevToolsActivePort")
    port.unlink(missing_ok=True)
    proc = subprocess.Popen([
        shutil.which("chromium"), "--headless", "--no-sandbox",
        "--remote-debugging-port=0", "--user-data-dir=" + profile,
        "--no-first-run", "about:blank"], stderr=subprocess.DEVNULL)
    cleanup.callback(stop, proc)
    try:
        for _ in range(200):
            if port.exists() and port.stat().st_size:
                break
            time.sleep(0.05)
        endpoint = "http://127.0.0.1:" + port.read_text().splitlines()[0]
        browser = pw.chromium.connect_over_cdp(endpoint, timeout=10000)
        context = browser.contexts[0]
    except BaseException:
        proc.kill()
        proc.wait()
        raise
    page = context.pages[0]
    page.set_default_timeout(12000)
    page.on("pageerror", lambda error: errors.append(error))
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    page.goto(url)
    return proc, page


errors = []
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler) as server:
    url = f"http://127.0.0.1:{server.server_port}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as profile, sync_playwright() as pw, ExitStack() as cleanup:
        proc, page = launch()
        page.check("#draftOn")
        page.evaluate("""()=>{
          for(const color of ['blue','red']){
            const c=canvas(220,320),g=c.getContext('2d')
            g.fillStyle=color;g.fillRect(0,0,220,320)
            g.fillStyle='white';g.font='18px sans-serif'
            g.fillText('فاکتور ۱۲۳ / 456',35,80)
            g.strokeStyle='black';g.strokeRect(10,100,200,90)
            g.beginPath();g.arc(160,230,32,0,2*Math.PI);g.stroke()
            add(c,color)
          }
          pages[0].light=12;paint(pages[0]);show()
        }""")
        page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.', exact=True).wait_for()
        # Compare every original RGBA byte, including page order and dimensions.
        snapshot = """async()=>Promise.all(pages.map(async({raw})=>{
          const {width,height}=raw
          const pixels=raw.getContext('2d').getImageData(0,0,width,height).data
          return [width,height,Array.from(new Uint8Array(
            await crypto.subtle.digest('SHA-256',pixels)))]
        }))"""
        expected = page.evaluate(snapshot)
        assert len(expected) == 2
        page.evaluate("""()=>{
          pages[0].light=25
          add(canvas(240,320),'unfinished')
          pages[2].raw.toBlob=()=>{document.body.dataset.encoding='pending'}
          show()
        }""")
        page.wait_for_selector('body[data-encoding=pending]')
        proc.kill()
        result = proc.wait(timeout=10)
        assert result < 0

        proc, page = launch()
        page.click("#draftRestore")
        page.locator("#thumbs button").nth(1).wait_for()
        assert page.evaluate("pages[0].light") == 12
        assert page.evaluate(snapshot) == expected
        # Kill after a successful put but before the transaction can commit.
        page.evaluate("""()=>{
          const put=IDBObjectStore.prototype.put
          IDBObjectStore.prototype.put=function(...args){
            const request=put.apply(this,args)
            if(this.name==='work' && this.transaction.db.name==='chapyar-draft'){
              request.addEventListener('success',()=>{
                // Keep a read pending until the disposable browser exits.
                const hold=()=>{this.count().onsuccess=hold}
                hold()
                document.body.dataset.write='pending'
              })
            }
            return request
          }
          pages[0].light=29
          add(canvas(240,320),'uncommitted');show()
        }""")
        page.wait_for_selector('body[data-write=pending]')
        proc.kill()
        assert proc.wait(timeout=10) < 0
        proc, page = launch()
        page.click("#draftRestore")
        page.locator("#thumbs button").nth(1).wait_for()
        assert page.evaluate("pages[0].light") == 12
        assert page.evaluate(snapshot) == expected

        # Exercise Chromium's own IndexedDB quota enforcement after recovery.
        session = page.context.new_cdp_session(page)
        session.send("Storage.overrideQuotaForOrigin", {
            "origin": url.rstrip("/"), "quotaSize": 1024,
        })
        page.evaluate("""()=>{
          const transaction=IDBDatabase.prototype.transaction
          IDBDatabase.prototype.transaction=function(...args){
            const tx=transaction.apply(this,args)
            if(this.name==='chapyar-draft' && tx.mode==='readwrite')
              tx.addEventListener('abort',()=>{window.abortReason=tx.error?.name})
            return tx
          }
          const c=canvas(1024,1024),g=c.getContext('2d')
          const image=g.createImageData(c.width,c.height)
          for(let i=0;i<image.data.length;i+=65536)
            crypto.getRandomValues(image.data.subarray(i,i+65536))
          g.putImageData(image,0,0)
          pages[0].light=35
          add(c,'over-quota');show()
        }""")
        page.get_by_text('ذخیره نشد. پیش از خروج',exact=False).wait_for()
        assert page.evaluate("window.abortReason") == "QuotaExceededError"
        assert page.evaluate("pages.length===3 && !draftOn.checked")
        proc.kill()
        assert proc.wait(timeout=10) < 0
        proc, page = launch()
        page.click("#draftRestore")
        page.locator("#thumbs button").nth(1).wait_for()
        assert page.evaluate("pages[0].light") == 12
        assert page.evaluate(snapshot) == expected
        # A failed update should be retryable without deleting the saved draft.
        session = page.context.new_cdp_session(page)
        origin = url.rstrip("/")
        session.send("Storage.overrideQuotaForOrigin", {"origin": origin, "quotaSize": 1024})
        page.evaluate("""()=>{
          pages[0].light=35
          add(canvas(320,480),'retry');show()
        }""")
        page.get_by_text('ذخیره نشد. پیش از خروج',exact=False).wait_for()
        assert page.is_visible('#draftRetry')
        # Repeated retries while full must retain edits and allow another retry.
        before_retry = page.evaluate(snapshot)
        page.evaluate("""()=>{
          window.quotaFailures=0
          const transaction=IDBDatabase.prototype.transaction
          IDBDatabase.prototype.transaction=function(...args){
            const tx=transaction.apply(this,args)
            if(this.name==='chapyar-draft' && tx.mode==='readwrite')
              tx.addEventListener('abort',()=>{
                if(tx.error?.name==='QuotaExceededError') window.quotaFailures++
              })
            return tx
          }
        }""")
        for attempt in range(1, 4):
            page.click('#draftRetry')
            page.wait_for_function('n=>window.quotaFailures===n', arg=attempt)
            page.wait_for_selector('#draftRetry:enabled')
            assert not page.is_checked('#draftOn')
            assert page.evaluate(snapshot) == before_retry
        # The successful retry must include changes made after the failures.
        page.evaluate('pages[0].light=41;paint(pages[0]);show()')
        session.send("Storage.overrideQuotaForOrigin", {"origin": origin})
        updated = page.evaluate(snapshot)
        assert len(updated) == 3
        page.click('#draftRetry')
        page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
        assert page.is_checked('#draftOn') and page.is_hidden('#draftRetry')
        proc.kill()
        assert proc.wait(timeout=10) < 0
        proc, page = launch()
        page.click("#draftRestore")
        page.locator("#thumbs button").nth(2).wait_for()
        assert page.evaluate("pages[0].light") == 41
        assert page.evaluate(snapshot) == updated
        assert not errors, errors
        proc.terminate()
        proc.wait(timeout=10)
    server.shutdown()
