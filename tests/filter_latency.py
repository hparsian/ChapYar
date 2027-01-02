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
          const script=renderGeometry.toString()+';'+balance.toString()+';const clamp='+clamp.toString()+';'+`
            let shadow
            const $=()=>({checked:shadow})
            onmessage=({data})=>{
              const {bitmap,light,contrast,mode}=data
              if(data.fault==='hang'){bitmap.close();return}
              if(data.fault==='error'){bitmap.close();throw Error('synthetic')}
              let img=data.img
              const begin=performance.now()
              if(bitmap){
                try{
                  const target=new OffscreenCanvas(1,1)
                  const ctx=renderGeometry({...data,src:bitmap},target)
                  img=ctx.getImageData(0,0,target.width,target.height)
                }finally{bitmap.close()}
              }
              const ready=performance.now()
              shadow=data.shadow
              if(data.fault==='active')postMessage({id:data.id,started:true})
              balance(img,img.width,img.height,light,mode,contrast)
              const result={id:data.id,output:img,read:ready-begin,filter:performance.now()-ready}
              // Simulate a reply already queued before the old worker stopped.
              if(data.fault==='stale')postMessage({id:data.id-1})
              postMessage(result,[img.data.buffer])
            }`
          const url=URL.createObjectURL(new Blob([script],{type:'text/javascript'}))
          let worker=new Worker(url),pending,serial=0,ignored=0
          function cancel(){
            if(!pending)return
            worker.terminate()
            worker=null
            pending.finish(null)
          }
          function run(data,timeout=5000,onStart){
            cancel()
            return new Promise((resolve,reject)=>{
              worker??=new Worker(url)
              const id=++serial
              function finish(result){
                if(pending?.id!==id)return
                clearTimeout(timer)
                pending=null
                resolve(result)
              }
              function fail(reason){
                if(pending?.id!==id)return
                worker.terminate()
                worker=null
                clearTimeout(timer)
                pending=null
                reject(Error('filter '+reason))
              }
              const timer=setTimeout(()=>fail('timeout'),timeout)
              pending={id,finish}
              worker.onmessage=e=>{
                if(e.data.id!==id){ignored++;return}
                if(e.data.started){onStart();return}
                finish(e.data)
              }
              worker.onerror=e=>{e.preventDefault();fail('error')}
              worker.onmessageerror=()=>fail('message')
              try{worker.postMessage({...data,id},[data.bitmap||data.img.data.buffer])}
              catch{data.bitmap?.close();fail('send')}
            })
          }
          try{
            // Reverse order on the second filter to reduce warm-up bias.
            for(const [mode,offscreen] of [[0,false],[0,true],[3,true],[3,false]]){
              p.turn=mode===3?1:0
              p.filter=mode
              paint(p)
              const {width:w,height:h}=p.c
              const expected=p.c.getContext('2d').getImageData(0,0,w,h).data
              await frame()
              const start=performance.now()
              const tick=new Promise(resolve=>setTimeout(()=>resolve(performance.now()-start),0))
              const ctx=offscreen?p.c.getContext('2d'):renderGeometry(p,p.c)
              const bitmap=offscreen?await createImageBitmap(p.src):null
              const img=offscreen?null:ctx.getImageData(0,0,w,h)
              const prepared=performance.now()
              const {output,read,filter}=await run({img,bitmap,turn:p.turn,fine:p.fine,
                mode,light:p.light,contrast:p.contrast||0,shadow:$('shadow').checked})
              const received=performance.now()
              ctx.putImageData(output,0,0)
              samples.push({path:offscreen?'bitmap':'buffer',mode,
                total:Math.round(performance.now()-start),tick:Math.round(await tick),
                prepare:Math.round(prepared-start),workerRead:Math.round(read),
                filter:Math.round(filter),dispatchAndWait:Math.round(received-prepared-read-filter)})
              if(output.data.length!==expected.length||!output.data.every((value,i)=>value===expected[i]))throw Error('pixel mismatch')
            }
            const request=async(fault,mode=3)=>({
              bitmap:await createImageBitmap(p.src),turn:p.turn,fine:p.fine,
              light:p.light,mode,contrast:p.contrast||0,shadow:$('shadow').checked,fault
            })
            const reference=p.c.toDataURL()
            const old=run(await request('hang',0))
            const next=run(await request('stale'))
            if(await old!==null)throw Error('stale result applied')
            const current=await next
            if(ignored!==1)throw Error('missing stale response')
            p.c.getContext('2d').putImageData(current.output,0,0)
            if(p.c.toDataURL()!==reference)throw Error('wrong response')
            const stopped=run(await request('hang'))
            cancel()
            if(await stopped!==null||pending)throw Error('cancel failed')
            let busy
            let started=false
            const interrupted=await run(await request('active',0),5000,()=>{
              started=true
              busy=worker
              cancel()
            })
            if(!started||interrupted!==null||pending||worker===busy)throw Error('active cancel failed')
            const recovered=await run(await request(null))
            p.c.getContext('2d').putImageData(recovered.output,0,0)
            if(p.c.toDataURL()!==reference)throw Error('restart output mismatch')
            for(const fault of ['error','hang']){
              const job=await request(fault)
              p.c.getContext('2d').clearRect(0,0,p.c.width,p.c.height)
              let failed=false
              try{await run(job,fault==='hang'?100:5000)}
              catch(error){
                if(error.message!=='filter '+(fault==='hang'?'timeout':'error'))throw error
                failed=true
                paint(p)
              }
              if(!failed||pending||p.c.toDataURL()!==reference)throw Error('fallback failed: '+fault)
            }
            if(!(await run(await request(null))))throw Error('restart failed')
          }finally{worker?.terminate();URL.revokeObjectURL(url)}
          return [samples,p.c.width,p.c.height,p.raw.toDataURL()===raw]
        }""")
        print(width,measurements)
        assert measurements[1:]==[2300,1600,True]
    assert not errors,errors
    browser.close()
server.shutdown()
