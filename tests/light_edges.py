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
      for(const stress of [null,'noise','shade','both','shadow','clutter']){
        const gaps=stress==='clutter'?[140]:stress==='shadow'?[140,2,0]:stress?[2,0]:[24,16,12,8,6,4,2,0];
        for(const gap of gaps){
          for(const corners of [
            [[80,60],[560,60],[560,420],[80,420]],
            [[105,45],[544,80],[575,410],[65,430]],
            [[168,30],[499,49],[482,448],[145,426]]
          ]){
            const c=canvas(640,480),g=c.getContext('2d');
            g.fillStyle='rgb('+Array(3).fill(252-gap)+')';
            g.fillRect(0,0,640,480);
            if(stress==='clutter'){
              for(let x=0;x<640;x+=16)for(let y=0;y<480;y+=16){
                g.fillStyle=(x+y)%32?'#435361':'#969a99';
                g.fillRect(x,y,16,16)
              }
            }
            g.fillStyle='#fcfcfc';g.beginPath();
            corners.forEach(p=>g.lineTo(...p));g.closePath();g.fill();
            g.fillStyle='#353535';g.font='18px sans-serif';
            for(let y=120;y<=360;y+=40)g.fillText('رسید آزمایشی ۱۲۳۴۵۶',200,y);
            if(stress==='shadow'){
              const shade=g.createRadialGradient(390,260,30,390,260,145);
              shade.addColorStop(0,'rgba(0,0,0,.32)');shade.addColorStop(1,'transparent');
              g.fillStyle=shade;g.fillRect(0,0,640,480)
            }else if(stress && stress!=='clutter'){
              const img=g.getImageData(0,0,640,480);
              let seed=19;
              for(let i=0;i<img.data.length;i+=4){
                seed=(Math.imul(seed,1664525)+1013904223)>>>0;
                const delta=(stress==='shade'?0:(seed%5)-2)-(stress==='noise'?0:Math.round(16*(i/4%640)/639));
                for(let k=0;k<3;k++)img.data[i+k]+=delta
              }
              g.putImageData(img,0,0)
            }
            const start=performance.now(),auto=detect(c),ms=performance.now()-start;
            const q=auto||c.proposal;
            const error=q?Math.max(...corners.map(([x,y],i)=>
              Math.hypot(q[i][0]*640-x,q[i][1]*480-y))):null;
            rows.push([stress,gap,auto?'auto':q?'suggest':'none',error,ms])
          }
        }
      }
      return rows
    }""")
    # 12 px is 1.5% of the diagonal. Do not require a crop on ambiguous inputs.
    assert len(results)==54
    for stress,gap,mode,error,ms in results:
        print(stress,gap,mode,error,ms)
        if stress=="shadow" and gap==2:
            assert mode!="auto"
        elif stress=="clutter" or gap==2:
            assert mode=="suggest", (stress,gap,mode)
        elif gap>=4:
            assert mode=="auto", (gap,mode)
        if mode!="none":
            assert gap>0 and error<=12, (gap,mode,error)
    assert sum(s=="shadow" and gap==2 and mode=="suggest"
               for s,gap,mode,_,_ in results)>=2
    assert not errors,errors
    browser.close()
server.shutdown()
