"""Run from project root with Python Playwright and Chromium."""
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
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert not page.is_visible('#choose')
    page.set_default_timeout(8000)
    page.evaluate("""async()=>{
      await navigator.serviceWorker.ready;
      const c=canvas(600,850),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,600,850);g.fillStyle='#18479c';
      g.font='24px sans-serif';g.fillText('فاکتور آزمایشی ۱۲۳',80,100);
      add(c,'فاکتور ۱۲۳.png');show()
    }""")
    page.click('#library')
    page.fill('#folderDoc','بایگانی')
    page.click('#storeDoc')
    page.select_option('#size','A4')
    page.click('#cancelOutput')
    assert page.is_visible('#vault') and not page.locator('#docs>div').count()
    page.click('#storeDoc')
    page.select_option('#size','A4')
    page.click('#confirmOutput')
    page.locator('#docs>div').wait_for()
    # Another tab replaces the same PDF under a different title before deletion.
    page.evaluate("""async()=>{
      window.originalDoc=records[0];
      await archiveTx(s=>s.put({...originalDoc,title:'نسخه تازه',date:originalDoc.date+1}))
    }""")
    page.once('dialog',lambda dialog:dialog.accept())
    page.locator('#docs button').filter(has_text='حذف').first.click()
    page.wait_for_function("!document.querySelector('#actions').disabled")
    assert page.evaluate("async()=> (await archiveTx(s=>s.get(originalDoc.id),true))?.title")== 'نسخه تازه'
    assert 'نسخه تازه' in page.inner_text('#docs')
    page.evaluate("async()=>{await archiveTx(s=>s.put(originalDoc));await refreshDocs();delete window.originalDoc}")
    assert page.evaluate("""async()=>{
      // A closed connection must not strand an offline session or replay a write.
      const old=await database();
      old.close();
      let writes=0;
      await archiveTx(s=>{writes++;return s.count()});
      const db=await database();
      db.dispatchEvent(new Event('versionchange'));
      const concurrent=await Promise.all([database(),database(),database()]);
      return writes===1 && db!==old && concurrent[0]!==db &&
        new Set(concurrent).size===1 && await archiveTx(s=>s.count(),true)===1;
    }""")
    # Overlapping imports of one PDF must keep the two distinct PDFs as well.
    assert page.evaluate("""async()=>{
      const base=records[0];
      const ids=['shared','left','right'];
      const docs=ids.map((id,i)=>({...base,id,title:id}));
      const outcomes=await Promise.allSettled([
        insertDocs([docs[0],docs[1],docs[0]]),
        insertDocs([{...docs[0],title:'other'},docs[2]])
      ]);
      const saved=await archiveTx(s=>s.getAll(),true);
      await archiveTx(s=>ids.forEach(id=>s.delete(id)));
      await refreshDocs();
      return outcomes.every(r=>r.status==='fulfilled') && saved.length===4 &&
        saved.find(d=>d.id==='shared').title==='shared' && records.length===1;
    }""")
    def download():
        with page.expect_download() as dl:
            page.click('#docs button:first-of-type')
        return dl.value.path().read_bytes()
    original=download()
    dims=original.split(b'/MediaBox [0 0 ')[1].split(b']')[0].split()
    assert [round(float(x)*25.4/72) for x in dims]==[210,297]
    # Simulate an unchanged model dependency already downloaded under v16.
    page.evaluate('''async()=>{
      const cache=await caches.open("chapyar-16");
      await cache.add("./ai/infer.js")
    }''')
    page.context.set_offline(True)
    page.reload()
    assert page.evaluate("async()=> (await (await fetch('./ai/infer.js')).text()).includes('importScripts')")
    assert not page.is_visible('#size')
    page.click('#library')
    page.locator('#docs>div').wait_for()
    for term in ['فاكتور 123','۱۲۳','١٢٣','بايگاني','فاکتور ۱۲۳','١٢٣   بايگاني فاكتور','فاکتور بایگانی']:
        page.fill('#searchDocs',term)
        assert page.locator('#docs>div').count()==1
    assert download()==original
    for w in (320,390,1280):
        page.set_viewport_size({'width':w,'height':820})
        assert page.evaluate("document.getElementById('vault').scrollWidth<=document.getElementById('vault').clientWidth")
    page.fill('#searchDocs','فاکتور ۴۵۶')
    assert page.locator('#docs>div').count()==0
    page.click('#resetSearch')
    assert page.evaluate("document.activeElement===$('searchDocs') && !$('searchDocs').value")
    assert not page.is_visible('#resetSearch') and download()==original
    page.fill('#searchDocs','123')
    page.locator('#docs button').nth(1).click()
    page.locator('article').wait_for()
    assert page.evaluate('pages.length===1') and not errors, errors
    browser.close()
server.shutdown()
