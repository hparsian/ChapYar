"""Run from web or extracted APK root with Playwright, Chromium and PyMuPDF."""
import base64
import fitz
import sys
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

stress = "--stress" in sys.argv
server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"),
        args=["--js-flags=--max-old-space-size=64"] if stress else [])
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
    if stress:
        # Deterministic high-frequency detail below the text and color markers.
        page.evaluate("""()=>{
          let seed=37
          for(const {c} of batch){
            const g=c.getContext('2d'), tile=g.createImageData(720,200)
            for(let j=0;j<tile.data.length;j+=4){
              seed=(Math.imul(seed,1664525)+1013904223)>>>0
              tile.data[j]=seed>>>24
              tile.data[j+1]=(seed>>>16)&255
              tile.data[j+2]=(seed>>>8)&255
              tile.data[j+3]=255
            }
            g.putImageData(tile,0,760)
            g.putImageData(tile,0,220)
          }
        }""")
    # A queued cancellation must run before the second image is encoded.
    assert page.evaluate("""async()=>{
      const encode=outputJPEG
      let calls=0
      outputJPEG=(...args)=>{
        if(++calls===1)setTimeout(()=>document.querySelector('#cancelPDF')?.click(),0)
        return encode(...args)
      }
      try{
        const pdf=await buildPDF(batch,false,1)
        return !pdf && calls===1 && batch.length===24
      }finally{outputJPEG=encode}
    }""")
    session=page.context.new_cdp_session(page)
    for count in (1,4):
        session.send('HeapProfiler.collectGarbage')
        before=session.send('Runtime.getHeapUsage')
        elapsed=page.evaluate("""async count=>{
          const start=performance.now()
          window.outputBlob=await buildPDF(batch,false,count)
          return performance.now()-start
        }""",count)
        after=session.send('Runtime.getHeapUsage')
        # Avoid copying the complete PDF into a Base64 string in the renderer.
        with page.expect_download() as pending:
            page.evaluate("""()=>{
              const a=document.createElement('a')
              a.href=URL.createObjectURL(outputBlob)
              a.download='batch.pdf'
              a.click()
              setTimeout(()=>URL.revokeObjectURL(a.href),1000)
            }""")
        download=pending.value
        raw=download.path().read_bytes()
        download.delete()
        assert len(raw)==page.evaluate('outputBlob.size')
        if stress:
            assert len(raw)>8_000_000
        page.evaluate('window.outputBlob=null')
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
