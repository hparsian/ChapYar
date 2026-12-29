"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page(viewport={"width":360,"height":800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert not page.is_visible('#choose')
    page.uncheck('#edges')
    page.evaluate("""()=>{
      const c=canvas(1200,850),g=c.getContext('2d');
      g.translate(1200,0);g.rotate(Math.PI/2);
      g.fillStyle='#d5ccbd';g.fillRect(0,0,850,1200);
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
    page.click('#cropView')
    assert page.evaluate('board.width<board.height')
    page.click('#auto')
    assert page.evaluate("!$('apply').disabled")
    page.click('#taps')
    box=page.locator('#board').bounding_box()
    for x,y in [(0.92,0.87),(0.06,0.04),(0.06,0.87),(0.92,0.04)]:
        page.touchscreen.tap(box['x']+box['width']*x,box['y']+box['height']*y)
    page.click('#apply',timeout=3000)
    page.click('#whiteView')
    assert page.evaluate("""()=>{
      const c=viewing.c,p=c.getContext('2d').getImageData(10,10,1,1).data;
      return Math.min(...p)>249&&Math.abs(c.width-731)<10&&Math.abs(c.height-996)<12
    }""")
    with page.expect_download(timeout=4000) as download:
        page.click('#saveView')
    data=download.value.path().read_bytes()
    assert data.startswith(b'\x89PNG') and int.from_bytes(data[20:24],'big')>980
    page.click('#cropView')
    assert page.evaluate('quad[0][0]<.08 && quad[2][1]>.85 && quad[2][1]<.9')
    page.locator('#edit').get_by_text('انصراف',exact=True).click()
    page.evaluate("viewer.close()")
    assert page.evaluate("""()=>{
      const first=pages[0],src=first.src,q=first.q;
      add(canvas(180,240),'second.jpg');show();
      let calls=0;const original=detect;
      try{
        detect=()=>{calls++;return null};
        $('edges').click();$('edges').click();
        return calls===1 && first.src===src && first.q===q && first.turn!==0
      }finally{detect=original}
    }""")
    assert not errors,errors
    browser.close()
server.shutdown()
