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
    page.set_default_timeout(5000)
    page.click('#cropView')
    page.click('#all')
    rect=page.locator('#board').bounding_box()
    x,y=rect['x']+10,rect['y']+10
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+6,y+4,steps=5)
    page.mouse.up()
    moved=page.evaluate('quad[0]')
    assert abs(moved[0]*rect['width']-6)<.2 and abs(moved[1]*rect['height']-4)<.2
    page.click('#all')
    page.click('#undoCrop')
    assert page.evaluate('quad[0]')==moved
    page.keyboard.press('Control+z')
    assert page.evaluate('quad[0]')==[0,0]
    page.keyboard.press('Control+Shift+z')
    assert page.evaluate('quad[0]')==moved
    page.click('#redoCrop')
    assert page.evaluate('quad[0]')==[0,0]
    for step in [10,5]:
        page.tap(f'[data-step="{step}"]')
        assert page.get_attribute(f'[data-step="{step}"]','aria-pressed')=='true'
        page.tap('[data-arrow=ArrowRight]')
        assert page.evaluate('quad[0][0]*849')==step
        page.tap('[data-arrow=ArrowLeft]')
    page.tap('[data-step="1"]')
    page.focus('#pickCorner')
    page.keyboard.press('ArrowLeft')
    assert page.evaluate('quad[0][0]===0')
    page.keyboard.press('ArrowRight')
    page.keyboard.press('Shift+ArrowDown')
    assert page.evaluate('quad[0][0]===1/849 && quad[0][1]===10/1199')
    page.tap('#undoCrop')
    assert page.evaluate('quad[0][0]===1/849 && quad[0][1]===0')
    page.keyboard.press('Shift+ArrowDown')
    assert page.is_disabled('#redoCrop')
    page.tap('#pickCorner')
    page.tap('[data-arrow=ArrowLeft]')
    assert page.evaluate('quad[1][0]===1-1/849')
    for width,height in [(320,640),(390,844),(1280,820)]:
        page.set_viewport_size(dict(width=width,height=height))
        assert page.evaluate('edit.scrollWidth<=edit.clientWidth')
    page.tap('[data-step="10"]')
    page.click('#apply')
    page.click('#cropView')
    assert page.evaluate('Math.abs(quad[0][0]-1/849)<1e-8 && Math.abs(quad[0][1]-10/1199)<1e-8')
    assert page.evaluate('cropStep===1')
    assert page.is_disabled('#undoCrop') and page.is_disabled('#redoCrop')
    assert page.evaluate('''()=>{
        const start=quad[0][0];
        for(let i=0;i<61;i++)nudge('ArrowRight',1);
        for(let i=0;i<60;i++)$('undoCrop').click();
        return $('undoCrop').disabled && Math.abs(quad[0][0]-start-1/849)<1e-8
    }''')
    page.click('#taps')
    assert not page.is_visible('#precision')
    page.click('#taps')
    page.locator('#edit').get_by_text('انصراف',exact=True).click()
    page.keyboard.press('Escape')
    page.focus('article section canvas')
    page.keyboard.press('Enter')
    assert page.is_visible('#zoom') and not errors,errors
    browser.close()
server.shutdown()
