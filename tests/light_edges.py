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
    results=page.evaluate("""()=>{
      const rows=[];
      for(const gap of [24,16,12,8,6,4,2,0]){
        for(const corners of [
          [[80,60],[560,60],[560,420],[80,420]],
          [[105,45],[544,80],[575,410],[65,430]],
          [[168,30],[499,49],[482,448],[145,426]]
        ]){
          const c=canvas(640,480),g=c.getContext('2d');
          g.fillStyle='rgb('+Array(3).fill(252-gap)+')';
          g.fillRect(0,0,640,480);
          g.fillStyle='#fcfcfc';g.beginPath();
          corners.forEach(p=>g.lineTo(...p));g.closePath();g.fill();
          g.fillStyle='#353535';g.font='18px sans-serif';
          for(let y=120;y<=360;y+=40)g.fillText('رسید آزمایشی ۱۲۳۴۵۶',200,y);
          const start=performance.now(),auto=detect(c),ms=performance.now()-start;
          const q=auto||c.proposal;
          const error=q?Math.max(...corners.map(([x,y],i)=>
            Math.hypot(q[i][0]*640-x,q[i][1]*480-y))):null;
          rows.push([gap,auto?'auto':q?'suggest':'none',error,ms])
        }
      }
      return rows
    }""")
    # 12 px is 1.5% of the diagonal. Do not require a crop on ambiguous inputs.
    assert len(results)==24
    for gap,mode,error,ms in results:
        print(gap,mode,error,ms)
        if gap>=4:
            assert mode=="auto", (gap,mode)
        if mode!="none":
            assert gap>0 and error<=12, (gap,mode,error)
    assert not errors,errors
    browser.close()
server.shutdown()
