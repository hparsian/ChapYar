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
    results=page.evaluate("""()=>[150,190,230].map(tone=>{
      const g=canvas(480,360).getContext('2d');
      const grey=v=>'rgb('+[v,v,v]+')';
      g.fillStyle=grey(tone);g.fillRect(0,0,480,360);
      g.fillStyle=grey(Math.round(.85*tone));g.font='24px sans-serif';
      for(let y=50;y<300;y+=40)g.fillText('رسید آزمایشی ۱۲۳۴۵۶',60,y);
      g.fillRect(50,310,300,2);
      g.strokeStyle='#2147a5';g.lineWidth=3;g.strokeRect(370,90,70,60);
      g.strokeStyle='#b52025';g.strokeRect(370,190,70,60);
      const img=g.getImageData(0,0,480,360);
      balance(img,480,360,0,0,0);
      const at=(x,y,k=0)=>img.data[(y*480+x)*4+k];
      return [at(20,20)-at(120,310),at(370,100,2)-at(370,100),at(370,200)-at(370,200,2),at(20,20)]
    })""")
    print(results)
    for contrast,blue,red,paper in results:
        assert contrast>=52 and blue>130 and red>130 and 248<=paper<=254
    assert not errors,errors
    browser.close()
server.shutdown()
