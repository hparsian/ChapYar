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
    page.evaluate("""()=>new Promise((resolve,reject)=>{
      const req=indexedDB.open('chapyar-draft')
      req.onsuccess=()=>{
        const tx=req.result.transaction('work','readwrite')
        tx.objectStore('work').put({id:'broken',rows:[],prefs:[0,false,false]},1)
        tx.oncomplete=()=>{req.result.close();resolve()}
        tx.onabort=()=>reject(tx.error)
      }
    })""")
    page.reload()
    page.click('#draftRestore')
    page.wait_for_function("!draftRestore.disabled || draftOn.checked")
    print(page.inner_text('#draftStatus'))
    assert page.evaluate('!draftOn.checked && pages.length===0 && !draftDelete.hidden')
    assert 'حذف نشد' in page.inner_text('#draftStatus')
    page.reload()
    page.wait_for_selector('#draftDelete')
    assert not errors, errors
    browser.close()
server.shutdown()
