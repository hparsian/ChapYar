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
    page.check('#shadow')
    values=page.evaluate("""()=>[80,96,120].flatMap(tone=>[0,7].map(mode=>{
      const g=canvas(600,400).getContext('2d');
      const gray=v=>'rgb('+[v,v,v]+')';
      g.fillStyle='#eee';g.fillRect(0,0,600,400);
      g.fillStyle=gray(tone);g.fillRect(30,30,360,340);
      g.fillStyle=gray(tone-9);g.fillRect(60,180,270,8);
      g.font='44px sans-serif';g.fillText('۱۲۳۴۵۶',80,130);
      const img=g.getImageData(0,0,600,400);
      const ink=[];
      for(let y=75;y<135;y++)for(let x=80;x<305;x++){
        const i=(600*y+x)*4;
        if(img.data[i]===tone-9)ink.push(i)
      }
      balance(img,600,400,0,mode,0);
      const at=y=>img.data[(600*y+190)*4];
      return [at(155),at(155)-at(184),ink.length,ink.filter(i=>at(155)-img.data[i]>=12).length]
    }))""")
    print(values)
    for paper,contrast,count,visible in values:
        assert paper>=230 and 25<=contrast<=50 and count>100 and visible>=count*.98
    assert not errors,errors
    browser.close()
server.shutdown()
