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
    assert not page.is_visible('#choose')
    page.set_default_timeout(20000)
    page.evaluate("""()=>{
      const c=canvas(3200,1800),g=c.getContext('2d');
      g.fillStyle='#eee';g.fillRect(0,0,3200,1800);
      g.fillStyle='#246';g.fillText('رسید ۱۲۳',100,120);
      setInterval(()=>g.fillRect(5,5,1,1),70);
      window.attempts=0;window.streams=[];
      navigator.mediaDevices.getUserMedia=async opts=>{
        if(opts.audio!==false)throw Error('audio');
        if(!attempts++)throw new DOMException('denied','NotAllowedError');
        let media=c.captureStream(10);media.getVideoTracks()[0].getCapabilities=()=>({torch:true});streams.push(media);return media
      }
    }""")
    page.uncheck('#edges')
    page.click('#cam')
    page.wait_for_selector('#reconnect')
    assert 'اجازه' in page.inner_text('#hint') and page.is_disabled('#snap')
    page.uncheck('#batchScan')
    page.click('#reconnect')
    page.wait_for_selector('#snap:enabled')
    result=page.evaluate("""()=>{
      const alloc=canvas, sizes=[];
      canvas=(w,h)=>{sizes.push(w*h);return alloc(w,h)};
      $('snap').click();
      return [Math.max(...sizes), pages[0].raw.width,pages[0].raw.height,!streams[0].active,!live.open]
    }""")
    print(result)
    assert result==[2300*1294,2300,1294,True,True] and not errors
    browser.close()
server.shutdown()
