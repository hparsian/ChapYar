"""Run from web or extracted APK root with Playwright, Chromium and PyMuPDF."""
import base64
import fitz
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page(has_touch=True,viewport={"width":390,"height":844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    page.evaluate("""()=>{
      W=210; H=297; M=10
      window.batch=Array.from({length:24},(_,i)=>{
        const c=canvas(720,960),g=c.getContext('2d')
        g.fillStyle='white';g.fillRect(0,0,720,960)
        g.fillStyle='black';g.font='32px sans-serif'
        g.fillText('فاکتور ۱۲۳۴۵۶ / '+(100+i),150,120)
        g.strokeRect(40,150,640,400)
        g.fillStyle=i%2?'red':'blue';g.fillRect(100,650,80,80)
        return {c}
      })
    }""")
    session=page.context.new_cdp_session(page)
    for count in (1,4):
        session.send('HeapProfiler.collectGarbage')
        before=session.send('Runtime.getHeapUsage')
        elapsed=page.evaluate("""count=>{
          const start=performance.now()
          window.outputBlob=makePDF(batch,false,count)
          return performance.now()-start
        }""",count)
        after=session.send('Runtime.getHeapUsage')
        data=page.evaluate("""()=>new Promise(resolve=>{
          const reader=new FileReader()
          reader.onload=()=>resolve(reader.result.split(',')[1])
          reader.readAsDataURL(outputBlob)
        })""")
        raw=base64.b64decode(data)
        print(count,round(elapsed,1),len(raw),after['usedSize']-before['usedSize'])
        with fitz.open(stream=raw,filetype='pdf') as doc:
            assert not doc.is_repaired and len(doc)==24//count
            for sheet in doc:
                images=sheet.get_image_info(xrefs=True)
                assert len(images)==count
                for slot,image in enumerate(images):
                    i=sheet.number*count+slot
                    ref=page.evaluate("i=>batch[i].c.toDataURL('image/jpeg',0.99).split(',')[1]",i)
                    assert doc.xref_stream_raw(image['xref'])==base64.b64decode(ref)
                    box=fitz.Rect(image['bbox'])
                    assert sheet.rect.contains(box) and not box.is_empty
                    pix=sheet.get_pixmap()
                    r,g,b=pix.pixel(int(box.x0+box.width*140/720),int(box.y0+box.height*690/960))
                    assert (r-b if i%2 else b-r)>180
    assert not errors,errors
    browser.close()
server.shutdown()
