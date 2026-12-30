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
    values=page.evaluate("""()=>[120,165,220].map(tone=>{
      const g=canvas(480,300).getContext('2d');
      g.fillStyle='#eee';g.fillRect(0,0,480,300);
      const rgb=(...v)=>'rgb('+v+')';
      g.fillStyle=rgb(tone,tone,tone);g.fillRect(0,0,320,300);
      g.fillStyle=rgb(tone-13,tone-10,tone);g.fillRect(40,90,200,2);
      g.fillStyle=rgb(tone,tone-10,tone-13);g.fillRect(40,160,200,2);
      g.fillStyle=rgb(tone-10,tone-10,tone-10);g.fillRect(40,200,200,2);
      const img=g.getImageData(0,0,480,300);
      balance(img,480,300,0,7,0);
      const diff=y=>img.data[(y*480+130)*4+2]-img.data[(y*480+130)*4];
      return [diff(90),-diff(160),diff(200),diff(40)]
    })""")
    print(values)
    for blue,red,gray,blank in values:
        assert 13<=blue<=20 and 13<=red<=20 and gray==blank==0
    assert not errors,errors
    browser.close()
server.shutdown()
