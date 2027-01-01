"""Touch viewport, real pixel budget and Chromium JS heap snapshots."""
import http.server
import shutil
import threading
from playwright.sync_api import sync_playwright

with http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page(has_touch=True,viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.uncheck('#edges')
    assert page.evaluate("matchMedia('(pointer:coarse)').matches")
    session=page.context.new_cdp_session(page)
    def heap():
        session.send('HeapProfiler.collectGarbage')
        return session.send('Runtime.getHeapUsage')['usedSize']
    before=heap()
    result=page.evaluate("""async()=>{
      const c=canvas(600,800),g=c.getContext('2d')
      const files=[]
      for(let i=0;i<24;i++){
        g.fillStyle='white';g.fillRect(0,0,600,800)
        g.fillStyle='blue';g.font='24px sans-serif';g.fillText('رسید ۱۲۳ / '+i,40,80)
        files.push(new File([await new Promise(r=>c.toBlob(r))],String(10+i)+'.png',{type:'image/png'}))
      }
      const first=await files[0].arrayBuffer()
      files.push(new File([makePDF([{c},{c},{c}])],'40.pdf',{type:'application/pdf'}),
                 new File([first],'50.png',{type:'image/png'}))
      await load(files)
      return [pages.map(p=>p.name),busy,$('msg').textContent,
              pages[0].raw.toDataURL()===pages.at(-1).raw.toDataURL()]
    }""")
    print('JS heap bytes after GC',before,heap())
    assert result[0]==[f'{i}.png' for i in range(10,34)]+['50.png'],result
    assert not result[1] and '40.pdf' in result[2] and result[3],result
    assert not errors,errors
    browser.close()
    server.shutdown()
