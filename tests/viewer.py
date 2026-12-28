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
    page.evaluate("""()=>{
      const c=canvas(1200,850),g=c.getContext('2d');
      g.translate(1200,0);g.rotate(Math.PI/2);
      g.fillStyle='white';g.fillRect(0,0,850,1200);
      g.font='20px sans-serif';g.fillStyle='black';g.textAlign='right';
      for(let y=100;y<950;y+=47){
        g.strokeRect(40,y,770,47);
        g.fillText('گزارش پرداخت آزمایشی شماره ۱۲۳۴۵۶۷۸۹',780,y+30)
      }
      add(c,'test');show()
    }""")
    page.click('#send')
    page.select_option('#dirn',index=0)
    assert 'به‌پهلو در صفحهٔ ۱' in page.inner_text('#sheetWarning')
    page.select_option('#detailPage','1')
    assert 'به‌پهلو' in page.inner_text('#sheetWarning')
    before=page.evaluate('proofSheet.toDataURL()')
    page.click('#flipPage')
    assert page.evaluate('pages[0].turn===0 && outputBatch[0]===pages[0]')
    assert page.evaluate('proofSheet.toDataURL()')!=before
    page.click('#flipPage')
    assert page.evaluate('proofSheet.toDataURL()')==before
    page.select_option('#dirn',index=1)
    assert not page.is_visible('#flipPage')
    assert 'به‌پهلو' not in page.inner_text('#sheetWarning')
    page.select_option('#dirn',index=2)
    assert 'به‌پهلو' in page.inner_text('#sheetWarning')
    page.select_option('#detailPage','1')
    page.click('#flipPage')
    assert 'بازگردانی' in page.inner_text('#flipPage')
    page.click('#cancelOutput')
    assert page.evaluate('pages[0].turn===0')
    page.click('article section canvas')
    assert page.evaluate('sideways(viewing.c)')
    page.click('#leftView')
    assert page.evaluate('!sideways(viewing.c) && viewing.turn===3 && W<H')
    for width,height in [(320,640),(390,844),(576,1280)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.wait_for_timeout(150)
        assert page.evaluate("viewer.scrollWidth<=viewer.clientWidth && preview.clientHeight<=$('viewArea').clientHeight+1")
    # Wheel zoom at a point on the scan.
    page.set_viewport_size(dict(width=1280,height=720))
    page.evaluate("document.body.style.minHeight='3000px'")
    page.wait_for_timeout(200)
    box=page.locator('#viewArea canvas').bounding_box()
    x,y=[round(box[k]+box[d]*.55) for k,d in [('x','width'),('y','height')]]
    page.mouse.move(x,y)
    pos=page.evaluate('scrollY')
    page.mouse.wheel(0,-120)
    page.wait_for_timeout(200); assert page.evaluate('zoomFactor>1')
    assert page.evaluate('scrollY')==pos
    enlarged=page.locator('#viewArea canvas').bounding_box()
    assert enlarged['width']>box['width']
    assert abs(enlarged['y']+enlarged['height']*.55-y)<2
    start=page.evaluate("viewportScan.scrollTop")
    page.mouse.down(); page.mouse.move(x,y-35); page.mouse.up()
    assert page.evaluate("viewportScan.scrollTop")>start+25
    page.mouse.wheel(0,360)
    page.wait_for_timeout(200); assert page.evaluate('zoomFactor===1')
    page.mouse.wheel(0,300)
    page.wait_for_timeout(180)
    assert page.evaluate('scrollY')==pos
    page.click('#actual')
    page.click('#fit')
    page.click('#undoView')
    assert page.evaluate('viewing.turn===0 && W>H')
    page.click('#leftView')
    page.click('#zoom .primary')
    assert page.evaluate('pages[0].c.height===1200 && pages[0].c.width===850')
    assert not errors,errors
    browser.close()
server.shutdown()
