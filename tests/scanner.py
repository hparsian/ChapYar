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
    result=page.evaluate("""()=>{
      const c=canvas(1000,800),g=c.getContext('2d');
      g.fillStyle='#282828';g.fillRect(0,0,1000,800);
      g.fillStyle='#dadada';g.beginPath();
      const P=[[110,90],[850,42],[930,730],[190,710]];
      P.forEach(([x,y])=>g.lineTo(x,y));g.closePath();g.fill();
      g.font='20px sans-serif';g.fillStyle='#666';
      for(let y=150;y<680;y+=34)g.fillText('Invoice 123456789   Document scanner test   987654',240,y);
      add(c,'scan');show();
      const q=pages[0].q;
      const img=g.createImageData(180,120);
      for(let i=0;i<21600;i++){
        const v=i%180===90?125:150;
        img.data.set([v,v,v,255],i*4)
      }
      balance(img,180,120,0,0,0);
      window.fake=c.captureStream(10);navigator.mediaDevices.getUserMedia=async()=>fake;
      setInterval(()=>g.drawImage(c,0,0),100);
      return [q&&Math.max(...q.map(([x,y],i)=>Math.hypot(x*1000-P[i][0],y*800-P[i][1]))),img.data[0]-img.data[360]]
    }""")
    print("Maximum corner error (px), faint stroke contrast",result)
    assert result[0] is not None and result[0]<10 and result[1]>25
    page.click('article details summary')
    page.select_option('article details select',index=2)
    page.locator('article details input').press('ArrowRight')
    assert page.evaluate('pages[0].fine===0.1 && pages[0].filter===1')
    assert "پیکسل" in page.inner_text(".resolution")
    with page.expect_download() as download:
        page.get_by_text("ذخیرهٔ PNG",exact=True).click()
    assert download.value.path().read_bytes()[:4]==bytes([137,80,78,71])
    page.click('#cam')
    page.check('#batchScan')
    page.check('#automatic')
    page.locator('article').nth(1).wait_for(timeout=12000)
    page.wait_for_timeout(1800)
    assert page.evaluate('pages.length===2 && live.open && pages[1].filter==null')
    page.click('#snap')
    page.locator('article').nth(2).wait_for(timeout=12000)
    page.once('dialog',lambda d:d.accept())
    page.click('#retryScan')
    page.get_by_text('پایان',exact=True).click()
    page.wait_for_timeout(400)
    assert page.evaluate("pages.length===2 && fake.getTracks()[0].readyState==='ended'")
    assert not errors,errors
    browser.close()
server.shutdown()
