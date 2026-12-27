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
    page.click('article section canvas')
    assert page.evaluate('sideways(viewing.c)')
    page.click('#leftView')
    assert page.evaluate('!sideways(viewing.c) && viewing.turn===3 && W<H')
    for width,height in [(320,640),(390,844),(576,1280)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.wait_for_timeout(150)
        assert page.evaluate("viewer.scrollWidth<=viewer.clientWidth && preview.clientHeight<=$('viewArea').clientHeight+1")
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
