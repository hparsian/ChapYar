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
    results=page.evaluate("""()=>{
      const results=[];
      for(const [a,b] of [[310,220],[96,290],[240,305],[300,90]])
      for(const angle of [0,12,26,-18])
      for(const bg of [55,216,232,235,241]){
        const c=canvas(900,900),g=c.getContext('2d');
        g.fillStyle='rgb('+[bg,bg,bg]+')';g.fillRect(0,0,900,900);
        g.translate(450,450);g.rotate(angle*Math.PI/180);
        const pts=[[-a,-b],[a,-b],[a,b],[-a,b]].map(([x,y])=>g.getTransform().transformPoint({x,y}));
        g.fillStyle='#eee';g.fillRect(-a,-b,2*a,2*b);
        g.fillStyle='#555';g.font='16px sans-serif';
        for(let y=-b+32;y<b-10;y+=27)g.fillText('صورت حساب ۱۲۳۴۵۶۷۸۹۰',-a+15,y,2*a-30);
        let q=detect(c);
        if(q)q=refineEdges(c,q);
        const error=q?Math.round(Math.max(...pts.map(p=>Math.min(...q.map(([x,y])=>Math.hypot(x*900-p.x,y*900-p.y)))))):null;
        results.push([a,angle,bg,error])
      }
      return results
    }""")
    failures=[r for r in results if r[-1] is None or r[-1]>12]
    print(len(results),len(failures),failures)
    rejected=page.evaluate("""()=>{
      const out=[];
      for(let kind=0;kind<8;kind++){
        const c=canvas(800,700),g=c.getContext('2d');
        g.fillStyle='#eee';g.fillRect(0,0,800,700);
        if(kind===1||kind===2){
          g.strokeStyle='#333';g.lineWidth=2;g.strokeRect(90,130,600,420);
          for(let j=160;j<550;j+=30)g.strokeRect(90,j,600,30);
          if(kind===2){g.font='24px sans-serif';g.fillStyle='black';g.fillText('فاکتور فروش ۱۲۳۴',100,70)}
        }
        if(kind===3){g.fillStyle='white';g.beginPath();g.arc(400,350,240,0,7);g.fill()}
        if(kind>=4&&kind<=6){g.fillStyle=["white","#ebebeb","#f1f1f1"][kind-4];g.fillRect(50,90,320,500);g.fillRect(430,90,320,500)}
        if(kind===7){g.fillStyle="#ebebeb";for(let j=120;j<580;j+=25)g.fillRect(90,j,620,3)}
        out.push(!detect(c))
      }
      return out
    }""")
    print("No auto crop",rejected)
    assert not failures and all(rejected) and not errors
    browser.close()
server.shutdown()
