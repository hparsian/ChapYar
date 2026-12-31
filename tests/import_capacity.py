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
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert not page.is_visible('#choose')
    page.set_default_timeout(9000)
    # Simulate a pixel budget that fits two images, with a larger one in between.
    for ext in ("png","jpeg"):
        result=page.evaluate("""async ext=>{
          const image=async(name,size)=>new File([
            await new Promise(resolve=>canvas(size,size).toBlob(resolve,"image/"+ext))
          ],name,{type:'image/'+ext})
          const small=await image('01.'+ext,200),large=await image('02.'+ext,3000)
          const last=await image('03.'+ext,200)
          checkCapacity=extra=>{
            if(pages.reduce((sum,p)=>sum+p.raw.width*p.raw.height,extra)>80000)
              throw Error('capacity')
          }
          const decode=HTMLImageElement.prototype.decode
          let calls=0
          HTMLImageElement.prototype.decode=function(){calls++;return decode.call(this)}
          await load([small,large,last,...Array(12).fill(last)])
          return [calls,pages.map(p=>p.name),busy,$('msg').textContent]
        }""",ext)
        print(result[:3])
        assert result[:3]==[2,['01.'+ext,'03.'+ext],False],result
        assert '02.'+ext in result[3] and '۱۲ فایل' in result[3],result
        page.reload()
    page.uncheck('#edges')
    # The original exceeds this budget, but the scaled page fits exactly.
    scaled=page.evaluate("""async()=>{
      const blob=await new Promise(resolve=>canvas(4600,400).toBlob(resolve))
      const file=new File([blob],'wide.png',{type:'image/png'})
      const slice=file.slice.bind(file),reads=[]
      file.slice=(start,end)=>{reads.push([start,end]);return slice(start,end)}
      checkCapacity=n=>{if(n>2300*200)throw Error('capacity')}
      await load([file])
      return [reads,pages.map(p=>[p.raw.width,p.raw.height])]
    }""")
    assert scaled==[[[0,24]],[[2300,200]]],scaled
    headers=page.evaluate("""()=>{
      const read=bytes=>jpegDimensions(Uint8Array.from(bytes).buffer)
      const progressive=[255,216,255,225,0,4,255,192,255,194,0,11,8,1,44,2,0,1,1,17,0]
      return [read(progressive),read(progressive.slice(0,-1)),read([255,216,255,225,0,0]),
              read([255,216,255,218,...progressive.slice(8)])]
    }""")
    assert headers==[[512,300],None,None,None],headers
    assert not errors,errors
    browser.close()
server.shutdown()
