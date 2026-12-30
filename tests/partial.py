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
      add(c,'sample');add(c,'two');add(c,'third');pages[0].turn=1;pages[0].light=8;paint(pages[0]);show()
    }""")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    page.evaluate("""()=>new Promise((resolve,reject)=>{
      const req=indexedDB.open('chapyar-draft')
      req.onsuccess=()=>{
        const tx=req.result.transaction('work','readwrite')
        const store=tx.objectStore('work'), read=store.get(1)
        read.onsuccess=()=>{
          read.result.rows[1].src=new Blob(['bad'],{type:'image/png'})
          read.result.rows.push({raw:read.result.rows[1].src},null,{}, {raw:read.result.rows[0].raw,src:'bad'})
          store.put(read.result,1)
        }
        tx.oncomplete=()=>{req.result.close();resolve()}
        tx.onabort=()=>reject(tx.error)
      }
    })""")
    for accept in (False,True):
        page.reload()
        page.evaluate("""()=>{
          const make=canvas;
          window.previousPixels=-1;
          let count=0, discarded;
          canvas=(w,h)=>{
            if(w===220 && h===320){
              count++;
              if(count===3)window.previousPixels=discarded.width*discarded.height;
            }
            const c=make(w,h);
            if(count===2 && w===220 && h===320)discarded=c;
            return c
          }
        }""")
        page.once('dialog',lambda d: d.accept() if accept else d.dismiss())
        page.click('#draftRestore')
        page.wait_for_selector("#draftDelete:enabled")
        names=page.evaluate('pages.map(p=>p.name)')
        print(names,page.inner_text('#draftStatus'))
        pixels=page.evaluate('window.previousPixels')
        print('skipped pixels still allocated',pixels)
        assert pixels==0
        assert names==(['sample','third'] if accept else [])
        assert page.evaluate('!draftOn.checked && !draftDelete.hidden')
    page.wait_for_timeout(800)
    page.reload()
    page.wait_for_selector('#draftRestore')
    assert '۷ صفحه' in page.inner_text('#draftStatus')
    assert not errors,errors
    browser.close()
server.shutdown()
