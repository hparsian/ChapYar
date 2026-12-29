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
    url='http://127.0.0.1:%s/'%server.server_port
    page.goto(url)
    page.locator('.studioV2').wait_for(timeout=4000)
    assert page.locator('#openStudio, a.classic, a[href*=studio]').count()==0
    assert page.locator('#workBar').count()==1
    page.uncheck('#edges')
    page.evaluate("""async()=>{
      await document.fonts.load('24px Vazir')
      for(let i=1;i<=3;i++){
       const c=canvas(760,1024),g=c.getContext('2d')
       g.fillStyle='white';g.fillRect(0,0,760,1024)
       g.fillStyle='#153854';g.font='bold 34px Vazir';g.textAlign='right'
       g.fillText('گزارش نمونهٔ فروش',690,108)
       g.fillStyle='#087969';g.fillRect(60,140,630,5)
       g.font='24px Vazir'
       for(let j=0;j<10;j++){
        g.fillStyle=j%2?'#f0f4f8':'#e2eeef';g.fillRect(60,210+j*58,630,55)
        g.fillStyle='#21445c';g.fillText('ردیف '+fa(j+1),650,246+j*58)
        g.fillText(fa(i*(j+5)*12400)+' ریال',330,246+j*58)
       }
       g.fillText('صفحهٔ '+fa(i),690,930)
       add(c,'گزارش '+fa(i))
      }
      show()
    }""")
    dock=page.locator("#mobileDock button")
    for w,h in [(320,568),(390,844),(768,1024)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate("""()=>{const r=document.querySelector("article:not([hidden]) figure").getBoundingClientRect();return r.top>=0 && r.bottom<=mobileDock.getBoundingClientRect().top && mobileDock.scrollWidth<=innerWidth}"""),w
    page.locator("#thumbs button").nth(1).click()
    dock.nth(3).click()
    assert page.evaluate("pages[1].turn===1 && pages[0].turn===0")
    page.keyboard.press("Control+z")
    dock.nth(2).click()
    assert page.is_visible("article:visible details[open]")
    dock.first.click()
    dock.last.click()
    page.click("#cancelOutput")
    page.set_viewport_size(dict(width=1280,height=900))
    assert not page.is_visible("#mobileDock")
    for w in [1440,390,320,960,1280]:
        page.set_viewport_size(dict(width=w,height=900))
        page.wait_for_timeout(120)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
    assert page.locator('#grid article:visible').count()==1
    page.locator('#thumbs button').nth(1).click()
    page.locator('article:visible').get_by_text('چرخش ↻',exact=True).click()
    assert page.evaluate('pages[1].turn===1')
    page.keyboard.press('Control+z')
    assert page.evaluate('pages[1].turn===0')
    page.keyboard.press('Control+y')
    assert page.evaluate('pages[1].turn===1')
    page.locator('#thumbs button').nth(1).drag_to(page.locator('#thumbs button').first)
    assert page.evaluate('pages[0].turn===1')
    page.click('#backEdit')
    assert page.evaluate('pages[1].turn===1')
    page.click('#backEdit')
    assert page.evaluate('pages[1].turn===0')
    page.locator('#thumbs button').nth(1).click()
    page.locator('article:visible .advice').get_by_text('مقایسهٔ تفاوت‌ها').click()
    assert page.locator('#differences canvas').count()==2
    page.locator('.hotspots button').nth(1).click(timeout=3000)
    assert page.evaluate("document.querySelector('#differences canvas').width<760")
    page.keyboard.press('Escape')
    page.locator('article:visible .quick button').first.click()
    page.click('#backEdit')
    assert page.evaluate('pages[1].light===0')
    page.click('#nextEdit')
    assert page.evaluate('pages[1].light===15')
    page.once('dialog',lambda dialog:dialog.accept())
    page.locator('article:visible').get_by_text('حذف',exact=True).click()
    assert page.evaluate('pages.length===2')
    page.click('#backEdit')
    assert page.evaluate('pages.length===3 && pages[1].light===15')
    page.locator('#thumbs button').nth(2).click()
    page.click('#send')
    assert page.is_visible('#size')
    page.select_option('#pageScope','current')
    assert page.evaluate('outputBatch.length===1 && outputBatch[0]===pages[2]')
    page.set_viewport_size(dict(width=320,height=660))
    assert page.evaluate('chooser.scrollWidth<=chooser.clientWidth')
    page.click('#cancelOutput')
    page.evaluate('navigator.serviceWorker.ready.then(()=>true)')
    page.context.set_offline(True)
    page.reload()
    page.locator('.studioV2').wait_for(timeout=5000)
    assert not page.is_visible('#size')
    assert not errors,errors
    browser.close()
server.shutdown()
