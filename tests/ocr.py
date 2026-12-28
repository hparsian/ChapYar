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
    page.on('console',lambda m: print(m.text[:150]) if m.type=='error' else None)
    page.evaluate("""async()=>{
      await document.fonts.load('50px Vazir');await navigator.serviceWorker.ready;
      const c=canvas(1300,550),g=c.getContext('2d');
      g.fillStyle='#fff';g.fillRect(0,0,1300,550);g.fillStyle='#222';g.font='50px Vazir';g.textAlign='right';g.direction='rtl';
      g.fillText('گزارش پرداخت شماره ۱۲۳۴۵۶۷۸۹۰',1200,140);
      g.fillText('جمع فاکتور آزمایشی ۱۲۳۴۵۶ ریال',1200,250);
      g.font='52px Arial';g.direction='ltr';g.fillText('Invoice 1234567890',1200,360);
      add(c,'test');show()
    }""")
    page.evaluate('readText(pages[0])')
    for w,h in [(320,640),(390,844),(1280,820)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate("readerDialog.scrollWidth<=readerDialog.clientWidth")
    assert page.evaluate("readJob.words.length>=3")
    assert 'پرداخت' in page.input_value('#result')
    assert page.is_visible('#digitsPanel')
    page.click('#findNumber')
    page.keyboard.insert_text('۱۲۳۴۵۶۷۸۹۰')
    page.click('#nextNumber')
    page.click('#findNumber')
    page.keyboard.insert_text('۱۲۳۴۵۶')
    with page.expect_download() as dl:
        page.click('#saveText')
    data=dl.value.path().read_bytes().decode('utf-8-sig')
    assert '۱۲۳۴۵۶۷۸۹۰' in data and '۱۲۳۴۵۶' in data.splitlines()[1]
    page.evaluate("() => { window.readerClosed = new Promise(done => readerDialog.addEventListener('close', () => done(true), {once:true})) }")
    page.keyboard.press('Escape')
    page.evaluate('window.readerClosed')
    assert page.evaluate("!readJob && !resultText.value && !$('numberText').textContent")
    page.context.set_offline(True)
    page.reload()
    page.evaluate('''async()=>{
      const c=canvas(800,300),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,800,300);
      g.fillStyle='black';g.font='50px Arial';g.fillText('Invoice 123456',100,130);
      add(c,'offline');show();await readText(pages[0])
    }''')
    assert '123456' in page.input_value('#result')
    page.evaluate("() => { window.readerClosed = new Promise(done => readerDialog.addEventListener('close', () => done(true), {once:true})) }")
    page.keyboard.press('Escape')
    page.evaluate('window.readerClosed')
    page.evaluate('''()=>{
      window.stopped=0;
      window.Tesseract={createWorker:async()=>({
        terminate:()=>window.stopped++,
        recognize:()=>new Promise(resolve=>window.finishOld=resolve)
      })};
      window.oldJob=readText(pages[0])
    }''')
    page.evaluate("() => { window.readerClosed = new Promise(done => readerDialog.addEventListener('close', () => done(true), {once:true})) }")
    page.keyboard.press('Escape')
    page.evaluate('window.readerClosed')
    assert page.evaluate('''async()=>{
      Tesseract.createWorker=async()=>({
        terminate:()=>{},recognize:async()=>({data:{text:'new page'}})
      });
      await readText(pages[0]);
      finishOld({data:{text:'previous page'}});
      await oldJob;
      return stopped===1 && resultText.value==='new page' && $('digitsPanel').hidden
    }''')
    for width in (320,1280):
        page.set_viewport_size({'width':width,'height':720})
        page.fill('#result','اصلاح ۱۲۳')
        assert 'ذخیره نشده' in page.inner_text('#editStatus')
        assert page.evaluate('readerDialog.scrollWidth<=readerDialog.clientWidth')
        page.once('dialog',lambda d:d.dismiss())
        page.keyboard.press('Escape')
        assert page.is_visible('#result') and page.input_value('#result')=='اصلاح ۱۲۳'
        page.fill('#result','new page')
        assert not page.inner_text('#editStatus')
    page.fill('#result','اصلاح')
    page.once('dialog',lambda d:d.accept())
    page.evaluate("() => { window.readerClosed = new Promise(done => readerDialog.addEventListener('close', () => done(true), {once:true})) }")
    page.click('#closeReader')
    page.evaluate('window.readerClosed')
    assert page.evaluate('!readJob && !resultText.value')
    assert not errors,errors
    browser.close()
server.shutdown()
