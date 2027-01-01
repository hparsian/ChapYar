"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_context(viewport={"width":390,"height":844}).new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    url='http://127.0.0.1:%s/'%server.server_port
    page.goto(url)
    page.set_default_timeout(12000)
    page.wait_for_selector('#draftOn:enabled')
    assert not page.is_checked('#draftOn')
    page.check('#draftOn')
    page.evaluate("""()=>{
      const c=canvas(220,320),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,220,320);g.fillStyle='blue';g.fillRect(20,30,50,50);
      add(c,'sample');add(c,'two');pages[0].turn=1;pages[0].light=8;paint(pages[0]);show()
    }""")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    page.reload()
    # Simulate a budget that fits exactly one of the two original pages.
    page.evaluate("""()=>{
      const make=canvas
      window.buffers=[]
      canvas=(w,h)=>{
        const c=make(w,h)
        if(w===220&&h===320)buffers.push(c)
        return c
      }
      checkCapacity=n=>{if(n>220*320)throw Error('capacity')}
    }""")
    page.click('#draftRestore')
    page.wait_for_selector('#draftRestore:enabled')
    assert 'حافظه' in page.inner_text('#draftStatus')
    sizes=page.evaluate('buffers.map(c=>c.width*c.height)')
    assert sizes==[0],sizes
    assert page.evaluate('pages.length===0 && !draftOn.checked')
    page.reload()
    # Simulate a PNG header beyond the budget without allocating a large image.
    page.evaluate("""()=>{
      const slice=Blob.prototype.slice
      window.decodes=0
      Blob.prototype.slice=function(start,end,...rest){
        if(this.type==='image/png' && start===0 && end===24){
          const header=new DataView(new ArrayBuffer(24))
          ;[0x89504e47,0x0d0a1a0a,13,0x49484452,8001,8000].forEach((v,i)=>header.setUint32(i*4,v))
          return new Blob([header])
        }
        return slice.call(this,start,end,...rest)
      }
      window.createImageBitmap=async()=>{decodes++;throw Error('unexpected decode')}
    }""")
    page.click('#draftRestore')
    page.wait_for_selector('#draftRestore:enabled')
    assert page.evaluate('decodes')==0, page.evaluate('decodes')
    assert 'حافظه' in page.inner_text('#draftStatus')
    page.reload()
    page.wait_for_selector('#draftRestore')
    # Simulate oversized decoded dimensions without actually allocating 256 MB.
    page.evaluate("""()=>{
      const original=createImageBitmap, make=canvas
      window.large=window.closedImages=0
      window.createImageBitmap=async blob=>{
        const bitmap=await original(blob)
        return {width:8001,height:8000,close(){bitmap.close();closedImages++}}
      }
      canvas=(w,h)=>{
        if(w===8001){large++;throw Error('oversized allocation')}
        return make(w,h)
      }
    }""")
    page.click('#draftRestore')
    page.wait_for_selector('#draftRestore:enabled')
    counts=page.evaluate('[large,closedImages,pages.length,draftOn.checked]')
    print(counts)
    assert counts==[0,1,0,False]
    assert 'حافظه' in page.inner_text('#draftStatus')
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(1).wait_for()
    assert page.evaluate('pages.length===2') and not errors,errors
    # Late capacity failures must release originals and render buffers on every retry.
    page.evaluate("""()=>{
      $('edges').checked=false
      for(let i=2;i<24;i++){
        const c=canvas(220,320),g=c.getContext('2d')
        g.fillStyle='white';g.fillRect(0,0,220,320)
        g.fillStyle='blue';g.fillText('رسید '+i,50,80)
        add(c,'receipt-'+i)
      }
      show()
    }""")
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()
    expected=page.evaluate("pages.map(p=>[p.name,p.raw.toDataURL()])")
    assert len(expected)==24
    page.reload()
    page.wait_for_selector('#draftRestore:enabled')
    page.evaluate("""()=>{
      const make=canvas, check=checkCapacity
      window.buffers=[]
      canvas=(...args)=>{const c=make(...args);buffers.push(c);return c}
      checkCapacity=n=>{if(n>23*220*320)throw Error('capacity');check(n)}
      window.resetBudget=()=>{canvas=make;checkCapacity=check}
    }""")
    for _ in range(3):
        page.evaluate('buffers.length=0')
        page.click('#draftRestore')
        page.wait_for_selector('#draftRestore:enabled')
        assert 'حافظه' in page.inner_text('#draftStatus')
        assert page.evaluate("""pages.length===0 && !draftOn.checked &&
          buffers.length>=46 && buffers.every(c=>!c.width && !c.height)""")
    page.evaluate('resetBudget()')
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(23).wait_for()
    assert page.evaluate("pages.map(p=>[p.name,p.raw.toDataURL()])")==expected
    assert page.is_checked('#draftOn') and not errors,errors
    browser.close()
server.shutdown()
