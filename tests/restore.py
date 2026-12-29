"""Run from project root with Python Playwright and Chromium."""
import threading
import io
import json
import zipfile
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    context=browser.new_context(viewport={"width":390,"height":844})
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert not page.is_visible('#choose')
    page.set_default_timeout(8000)
    page.evaluate("""async()=>{
      await navigator.serviceWorker.ready;
      const c=canvas(460,600),g=c.getContext('2d');
      for(let i=1;i<=2;i++){
        g.fillStyle='white';g.fillRect(0,0,460,600);
        g.fillStyle='#134566';g.font='24px sans-serif';
        g.fillText('فاکتور آزمایشی '+fa(i),30,80);
        await insertDocs([await inspectPDF(makePDF([{c}]),'سند '+fa(i),'ساختگی')])
      }
    }""")
    page.click('#library')
    page.click('#protect summary')
    page.fill('#searchDocs','سند ۱')
    assert page.is_disabled('#backup') and page.is_disabled('#locked')
    page.select_option('#backupScope','results')
    other=page.context.new_page()
    other.goto(page.url)
    other.evaluate("""async()=>{
      const docs=await archiveTx(s=>s.getAll(),true);
      window.removed=docs.find(d=>d.title==='سند ۱');
      await archiveTx(s=>s.delete(removed.id))
    }""")
    downloads=[]
    page.on('download',lambda dl:downloads.append(dl))
    page.click('#backup')
    page.locator('#actions:not([disabled])').wait_for()
    assert 'فایل ساخته نشد' in page.inner_text('#notice')
    assert not downloads and page.locator('#docs>div').count()==0
    assert page.input_value('#searchDocs')=='سند ۱' and page.is_disabled('#backup')
    other.evaluate('async()=>{await archiveTx(s=>s.put(removed))}')
    other.close()
    page.select_option('#backupScope','all')
    page.click('#backup')
    page.locator('#actions:not([disabled])').wait_for()
    assert not downloads and page.locator('#docs>div').count()==1
    page.select_option('#backupScope','results')
    with page.expect_download() as partial:
        page.click('#backup')
    with zipfile.ZipFile(partial.value.path()) as z:
        entries=json.loads(z.read('chapyar.json'))['list']
        assert len(entries)==1 and entries[0]['title']=='سند ۱'
        assert len(z.namelist())==2
    page.locator('#actions:not([disabled])').wait_for()
    key='test-only-123456'
    page.fill('#pass1',key)
    page.fill('#pass2',key)
    with page.expect_download() as dl:
        page.click('#locked')
    encrypted=dl.value.path().read_bytes()
    assert encrypted.startswith(b'CYB1')
    with page.expect_download() as dl:
        page.click('#backup')
    plain=dl.value.path().read_bytes()
    page.evaluate('async()=>{await archiveTx(s=>s.clear());await refreshDocs()}')
    page.context.set_offline(True)
    def check(data,password='',zipfile=False):
        page.locator('#actions:not([disabled])').wait_for()
        page.fill('#pass1',password)
        page.set_input_files('#restore',dict(name='demo.zip' if zipfile else 'demo.cyb',
                                              mimeType='application/octet-stream',buffer=data))
        assert page.input_value('#pass1')==''
    malformed=io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(plain)) as source,zipfile.ZipFile(malformed,'w') as dest:
        for name in source.namelist():
            content=source.read(name)
            if name=='chapyar.json':
                metadata=json.loads(content)
                metadata['list'][1]['pages']+=1
                content=json.dumps(metadata).encode()
            dest.writestr(name,content)
    check(malformed.getvalue(),zipfile=True)
    page.locator('#notice',has_text='مطابقت ندارد').wait_for()
    assert page.evaluate('archiveTx(s=>s.count(),true)')==0
    check(encrypted,'wrong-password')
    page.locator('#notice',has_text='رمز درست نیست').wait_for()
    assert page.locator('#docs>div').count()==0
    check(encrypted,key)
    page.locator('#restoreReview[open]').wait_for()
    assert page.inner_text('#backupNew')=='۲' and page.inner_text('#backupPages')=='۲'
    assert page.locator('#restoreList li').count()==2
    assert 'سند ۱' in page.inner_text('#restoreList') and 'ساختگی' in page.inner_text('#restoreList')
    for width in [320,390,1280]:
        page.set_viewport_size(dict(width=width,height=720))
        assert page.evaluate('review.scrollWidth<=review.clientWidth')
    page.keyboard.press('Escape')
    page.locator('#notice',has_text='تغییر نکرد').wait_for()
    assert page.locator('#docs>div').count()==0
    check(encrypted,key)
    page.click('#commitRestore')
    page.locator('#docs>div').nth(1).wait_for()
    check(plain,zipfile=True)
    page.locator('#restoreReview[open]').wait_for()
    assert page.inner_text('#backupKnown')=='۲' and not page.is_visible('#commitRestore')
    page.click('#cancelRestore')
    page.locator('#actions:not([disabled])').wait_for()
    assert page.locator('#docs>div').count()==2 and not errors,errors
    assert page.locator('#restoreList li').count()==0
    other=context.new_page()
    other.goto(page.url)
    other.evaluate('''async()=>{
      const docs=await archiveTx(s=>s.getAll(),true);
      await archiveTx(s=>s.delete(docs[0].id))
    }''')
    check(plain,zipfile=True)
    page.locator('#restoreReview[open]').wait_for()
    assert page.inner_text('#backupNew')=='۱'
    other.evaluate('async()=>{await archiveTx(s=>s.clear())}')
    page.click('#commitRestore')
    page.locator('#notice',has_text='سندی بازیابی نشد').wait_for()
    assert page.evaluate('archiveTx(s=>s.count(),true)')==0
    check(encrypted,key)
    page.locator('#restoreReview[open]').wait_for()
    page.uncheck('#pickAll')
    assert page.is_disabled('#commitRestore')
    row=page.locator('#restoreList li').filter(has_text='سند ۲')
    row.locator('input').check()
    assert page.evaluate("$('pickAll').indeterminate")
    assert '۱ سند' in page.inner_text('#commitRestore')
    page.check('#pickAll')
    page.fill('#restoreSearch','۹۹۹')
    assert page.is_disabled('#commitRestore')
    page.fill('#restoreSearch','٢ ساختگي سند')
    page.press('#restoreSearch','Enter')
    assert page.locator('#restoreList li:visible').count()==1
    assert '۱ سند' in page.inner_text('#commitRestore')
    page.click('#commitRestore')
    page.locator('#actions:not([disabled])').wait_for()
    assert page.input_value('#restoreSearch')==''
    assert page.evaluate('records.map(r=>r.title)')==['سند ۲']
    check(plain,zipfile=True)
    page.locator('#restoreReview[open]').wait_for()
    assert page.locator('#restoreList input').count()==1
    assert 'سند ۱' in page.inner_text('#restoreList label')
    page.click('#cancelRestore')
    assert not errors,errors
    browser.close()
server.shutdown()
