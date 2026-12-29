"""Run from project root with Python Playwright and Chromium."""
import re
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
    page.set_default_timeout(12000)
    page.uncheck('#edges')
    page.evaluate("""()=>{
      const c=canvas(900,900),g=c.getContext('2d');
      g.fillStyle='#353535';g.fillRect(0,0,900,900);
      for(let j=0;j<900;j+=20){g.fillStyle='#9e8170';g.fillRect(0,j,900,9)}
      g.fillStyle='#eee';g.fillRect(225,130,450,640);
      g.fillStyle='#444';g.font='17px sans-serif';g.textAlign='right';
      for(let j=0;j<13;j++){g.strokeRect(255,200+j*36,390,36);g.fillText('صورت حساب آزمایشی '+j,620,225+j*36)}
      add(c,'test');show()
    }""")
    page.click('article section canvas')
    page.click('#cropView')
    page.click('#smartCrop')
    page.locator('#undoCrop:enabled').wait_for()
    assert page.evaluate('quad.every(([x,y],i)=>Math.hypot(x*900-[225,675,675,225][i],y*900-[130,130,770,770][i])<12)')
    page.click('#undoCrop')
    assert page.evaluate('quad[0][0]===0')
    page.click('#all')
    page.click('#apply')
    page.click('#orientView')
    page.locator('#axisHint').filter(has_text=re.compile('جهت قطعی|جهت فعلی|پیشنهاد مدل')).wait_for()
    assert page.evaluate('viewing.turn===0')
    values=page.evaluate("""()=>{
      const g=canvas(640,320).getContext('2d');
      g.fillStyle='#eee';g.fillRect(0,0,640,320);
      g.fillStyle='#777';g.fillRect(0,0,316,320);
      g.fillStyle='#444';g.fillRect(20,40,400,2);
      g.fillStyle='#073791';g.fillRect(350,150,100,6);
      const img=g.getImageData(0,0,640,320);
      balance(img,640,320,0,7,0);
      const pixel=(x,y,k=0)=>img.data[(y*640+x)*4+k];
      return [pixel(312,150),pixel(50,40),pixel(380,152,2)-pixel(380,152)]
    }""")
    print(values)
    assert values[0]>240 and values[1]<155 and values[2]>75
    page.evaluate("navigator.serviceWorker.ready.then(()=>true)")
    page.context.set_offline(True)
    page.reload()
    assert page.evaluate("""async()=>{
      const c=canvas(320,320);
      const o=await inferDocument('ori',c),q=await inferDocument('corners',c);
      return o.scores.length===4 && q.confidences.length===4
    }""")
    assert not errors,errors
    browser.close()
server.shutdown()
