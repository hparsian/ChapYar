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
    results=page.evaluate("""()=>[-6,-8,-10,-14,-18,-20,6,8,10,14,30,60].map(delta=>{
      const c=canvas(640,800),g=c.getContext('2d');
      g.fillStyle='#282828';g.fillRect(0,0,640,800);
      const corners=[[78,92],[552,63],[574,706],[58,740]];
      g.beginPath();for(const p of corners)g.lineTo(...p);
      g.closePath();g.fillStyle='rgb('+[40+delta,40+delta,40+delta]+')';g.fill();
      g.fillStyle='#151515';g.font='22px sans-serif';
      for(let y=160;y<680;y+=50)g.fillText('سند آزمایشی ۱۲۳۴۵۶',160,y);
      const auto=detect(c),q=auto||c.proposal;
      if(delta<0&&delta>=-10&&auto)throw Error('ambiguous crop');
      return q?Math.max(...q.map(([x,y],i)=>Math.hypot(x*640-corners[i][0],y*800-corners[i][1]))):null
    })""")
    print(results)
    assert all(d is not None and d<12 for d in results)
    assert page.evaluate('''()=>{
      const c=canvas(640,800),g=c.getContext('2d');
      g.fillStyle='#282828';g.fillRect(0,0,640,800);
      if(detect(c)||c.proposal)return false;
      g.fillStyle='#202020';g.fillRect(90,90,450,610);
      add(c,'sample');
      return pages[0].proposal && !pages[0].q && pages[0].raw===pages[0].src
    }''')
    assert not errors,errors
    browser.close()
server.shutdown()
