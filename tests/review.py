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
    page.uncheck('#edges')
    page.select_option('#mode',index=2)
    page.evaluate("""async()=>{
      await document.fonts.load('22px Vazir');
      for(const type of ['blank','tiny','faint','text','copy','dark']){
       const scale=type==='faint'?2:1;
       const c=canvas(600*scale,800*scale),g=c.getContext('2d');
       g.scale(scale,scale);
       g.fillStyle=type==='dark'?'#565656':'white';g.fillRect(0,0,600,800);
       g.fillStyle=type==='faint'?'#dcdcdc':'#141414';
       if(type==='tiny')g.fillText('۱۲۳',100,100);
       else if(type!=='blank'){
        g.font='22px Vazir';
        for(let y=80;y<710;y+=36)g.fillText('فاکتور آزمایشی شماره ۱۲۳۴۵۶۷۸۹۰',90,y)
       }
       add(c,type)
      }
      show()
    }""")
    labels=page.locator('#reviewRail button').all_text_contents()
    print(labels)
    assert 'سفید' in labels[0] and 'سفید' not in labels[1]
    assert 'کم‌رنگ' in labels[2] and 'شبیه' in labels[4] and 'تیره' in labels[5]
    assert 'شبیه' not in labels[3]
    for width in (320,390,900,1280):
        page.set_viewport_size(dict(width=width,height=820))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
    page.click('#save')
    page.select_option('#size','A5')
    page.select_option('#detailPage','3')
    assert 'کم‌رنگ' in page.inner_text('#sheetWarning')
    assert 'وضوح این صفحه' not in page.inner_text('#sheetWarning')
    page.click('#sheetFit')
    assert 'کم‌رنگ در صفحهٔ ۳' in page.inner_text('#sheetWarning')
    page.click('#sheetNext')
    assert 'کم‌رنگ' not in page.inner_text('#sheetWarning')
    page.select_option('#detailPage','6')
    assert 'زمینهٔ تیره در صفحهٔ ۶' in page.inner_text('#sheetWarning')
    page.select_option('#perSheet','4')
    warning=page.inner_text('#sheetWarning')
    assert 'سفید در صفحهٔ ۱' in warning and 'کم‌رنگ در صفحهٔ ۳' in warning
    assert 'تیره' not in warning and '۲' not in warning.split('سفید در صفحهٔ ')[1]
    page.click('#sheetNext')
    assert 'تیره در صفحهٔ ۶' in page.inner_text('#sheetWarning')
    assert 'سفید' not in page.inner_text('#sheetWarning')
    assert page.evaluate('outputBatch.length===6 && outputBatch.every((p,i)=>p===pages[i])')
    page.click('#cancelOutput')
    original=page.evaluate("pages.map(p=>p.c.toDataURL())")
    page.click('#runLab')
    page.locator('#acceptLab').wait_for(timeout=7000)
    print(page.evaluate("labJob.items.map(v=>[v.p.name,v.from,v.to])"))
    assert page.evaluate("labJob.items.every(v=>v.to>v.from) && labJob.items.length===2")
    for w in [320,390,1280]:
        page.set_viewport_size(dict(width=w,height=820))
        assert page.evaluate('lab.scrollWidth<=lab.clientWidth')
    page.click('#closeLab')
    assert page.evaluate("pages.map(p=>p.c.toDataURL())")==original
    page.click('#runLab')
    page.locator('#acceptLab').wait_for(timeout=7000)
    page.locator('#choices button').last.click()
    page.uncheck('#useTone')
    page.click('#acceptLab')
    assert page.evaluate("pages.map(p=>p.c.toDataURL())")[:2]==original[:2]
    assert page.evaluate("pages[2].c.toDataURL()")!=original[2]
    assert page.evaluate("pages.slice(3).map(p=>p.c.toDataURL())")==original[3:]
    page.get_by_text('لغو اصلاح پیشنهادی',exact=True).first.click()
    assert page.evaluate("pages.map(p=>p.c.toDataURL())")==original
    page.locator('#reviewRail button').nth(2).click()
    assert page.evaluate("document.activeElement===$('grid').children[2]")
    before=page.evaluate('pages[2].c.toDataURL()')
    page.get_by_text('تقویت نوشته',exact=True).first.click()
    assert page.evaluate("pages[2].filter===6 && pages[3].filter==null && pages.length===6")
    assert page.evaluate('pages[2].c.toDataURL()')!=before
    page.get_by_text('لغو اصلاح پیشنهادی',exact=True).first.click()
    assert page.evaluate('pages[2].c.toDataURL()')==before
    page.evaluate("""async()=>{
      const bag=new DataTransfer();
      const c=canvas(320,480);
      bag.items.add(new File([await new Promise(ok=>c.toBlob(ok))],'copy.png',{type:'image/png'}));
      window.pasteTest=()=>document.body.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,clipboardData:bag}));
      outputDialog('print');pasteTest()
    }""")
    assert page.evaluate('pages.length===6 && !busy')
    page.click('#cancelOutput')
    page.evaluate("pasteTest()")
    page.locator('#grid article').nth(6).wait_for(timeout=10000)
    assert page.evaluate("pages[6].name==='copy.png'")
    assert not errors,errors
    browser.close()
server.shutdown()
