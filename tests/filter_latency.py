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
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    for width,height in [(390,844),(1366,768)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.goto('http://127.0.0.1:%s/'%server.server_port)
        page.uncheck('#edges')
        measurements=page.evaluate("""async()=>{
          const c=canvas(1600,2300),g=c.getContext('2d')
          g.fillStyle='#dedad7';g.fillRect(0,0,c.width,c.height)
          g.fillStyle='#242424';g.font='40px sans-serif'
          for(let y=100;y<2200;y+=80){
            g.strokeRect(80,y-55,1400,80)
            g.fillText('فاکتور ۱۲۳۴ / 5678',880,y)
          }
          g.strokeStyle='blue';g.lineWidth=8
          g.beginPath();g.arc(340,1900,120,0,2*Math.PI);g.stroke()
          add(c,'invoice');show()
          const p=pages[0],raw=p.raw.toDataURL(),samples=[]
          const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve))
          for(const mode of [2,0,3,0,3]){
            await frame()
            p.filter=mode
            const start=performance.now()
            const tick=new Promise(resolve=>setTimeout(()=>resolve(performance.now()-start),0))
            paint(p)
            samples.push([mode,Math.round(performance.now()-start),Math.round(await tick)])
          }
          // Isolated candidate for the filter stage. No production UI changes.
          const script=balance.toString()+';const clamp='+clamp.toString()+';'+`
            let shadow
            const $=()=>({checked:shadow})
            onmessage=({data})=>{
              const {img,light,contrast,mode}=data
              shadow=data.shadow
              balance(img,img.width,img.height,light,mode,contrast)
              postMessage(img,[img.data.buffer])
            }`
          const url=URL.createObjectURL(new Blob([script],{type:'text/javascript'}))
          const worker=new Worker(url)
          try{
            for(const mode of [0,3]){
              p.filter=mode
              paint(p)
              const {width:w,height:h}=p.c
              const expected=p.c.getContext('2d').getImageData(0,0,w,h).data
              await frame()
              const start=performance.now()
              const tick=new Promise(resolve=>setTimeout(()=>resolve(performance.now()-start),0))
              const ctx=renderGeometry(p,p.c)
              const img=ctx.getImageData(0,0,w,h)
              const output=await new Promise((resolve,reject)=>{
                const timer=setTimeout(()=>reject(Error('worker timeout')),5000)
                worker.onmessage=e=>{clearTimeout(timer);resolve(e.data)}
                worker.onerror=e=>{clearTimeout(timer);reject(Error(e.message))}
                worker.postMessage({img,mode,light:p.light,contrast:p.contrast||0,
                                    shadow:$('shadow').checked},[img.data.buffer])
              })
              ctx.putImageData(output,0,0)
              samples.push(['worker',mode,Math.round(performance.now()-start),Math.round(await tick)])
              if(!output.data.every((value,i)=>value===expected[i]))throw Error('pixel mismatch')
            }
          }finally{worker.terminate();URL.revokeObjectURL(url)}
          return [samples,p.c.width,p.c.height,p.raw.toDataURL()===raw]
        }""")
        print(width,measurements)
        assert measurements[1:]==[1600,2300,True]
    assert not errors,errors
    browser.close()
server.shutdown()
