"""Run from project root with Python Playwright and Chromium."""
import re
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
    samples=page.evaluate("""async()=>{
      await document.fonts.load('32px Vazir');
      const w=640,h=440,g=canvas(w,h).getContext('2d');
      g.fillStyle='rgb(241,235,221)';g.fillRect(0,0,w,h);
      g.fillStyle='rgb(213,222,239)';g.fillRect(120,60,240,2);
      g.fillStyle='rgb(240,215,215)';g.fillRect(120,100,240,2);
      g.fillStyle='#999';g.fillRect(100,150,420,9);
      g.fillStyle='#cfcfcf';g.font='32px Vazir';g.fillText('۱۲۳۴۵۶۷۸۹۰',150,250);
      g.fillStyle='rgb(120,117,110)';g.fillRect(0,300,316,140);
      const img=g.getImageData(0,0,w,h),orig=img.data.slice();
      const start=performance.now();
      balance(img,w,h,0,7,0);
      const time=Math.round(performance.now()-start);
      const pixel=(x,y)=>Array.from(img.data.slice((y*w+x)*4,(y*w+x)*4+3));
      let ink=0,kept=0;
      for(let y=210;y<270;y++)for(let x=140;x<530;x++){
        const i=4*(y*w+x);
        if(orig[i]<=210){ink++;if(img.data[i]<230)kept++}
      }
      return {paper:pixel(80,80),shadow:pixel(312,350),blue:pixel(200,60),red:pixel(200,100),line:pixel(200,154),ink,kept,time}
    }""")
    print(samples)
    strokes=page.evaluate("""()=>{
      const out=[],w=560,h=420;
      for(const mode of [0,6,7])for(const shade of [244,165]){
        const g=canvas(w,h).getContext('2d');
        g.fillStyle='#f4f4f4';g.fillRect(0,0,w,h);
        g.fillStyle='rgb('+[shade,shade,shade]+')';g.fillRect(0,0,390,h);
        const ink=shade-30;
        g.fillStyle='rgb('+[ink,ink,ink]+')';
        g.fillRect(50,96,240,9);g.fillRect(205,165,9,180);
        g.beginPath();g.moveTo(55,190);g.lineTo(160,295);g.lineWidth=7;
        g.strokeStyle=g.fillStyle;g.stroke();
        const img=g.getImageData(0,0,w,h);balance(img,w,h,0,mode,0);
        const read=(x,y)=>img.data[4*(y*w+x)];
        out.push([mode,shade,read(110,65),read(110,100),read(209,240),read(110,245)])
      }
      return out
    }""")
    print(strokes)
    for mode,shade,paper,*marks in strokes:
        assert paper>=245 and paper-max(marks)>=25,(mode,shade,paper,marks)
    assert min(samples['paper'])>=250 and min(samples['shadow'])>=245
    assert samples['blue'][2]-samples['blue'][0]>=20
    assert samples['red'][0]-samples['red'][1]>=20
    assert max(samples['line'])<180
    assert samples['ink']>200 and samples['kept']/samples['ink']>.98
    page.uncheck('#edges')
    page.select_option('#mode',index=7)
    assert page.is_visible('#toneHelp') and 'همیشه' in page.inner_text('#toneHelp')
    for width in (320,390,1280):
        page.set_viewport_size(dict(width=width,height=844))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.evaluate("""()=>{
      const src=canvas(800,500),g=src.getContext('2d');
      g.fillStyle='#d5ccbd';g.fillRect(0,0,800,500);
      g.fillStyle='#247';g.fillRect(30,30,60,60);
      add(src,'sample');show()
    }""")
    page.click('article section canvas')
    page.click('#leftView')
    page.click('#actual')
    page.evaluate("document.querySelector('#viewArea').scrollTop=100")
    state="""()=>[preview.width,preview.height,preview.style.width,$('viewArea').scrollTop,
          preview.getContext('2d').getImageData(150,150,1,1).data[0]]"""
    filtered=page.evaluate(state)
    page.click('#toneProof')
    raw=page.evaluate(state)
    assert raw[:4]==filtered[:4] and raw[4]==213 and filtered[4]>248
    assert page.is_disabled('#saveView')
    page.click('#toneProof')
    assert page.evaluate(state)==filtered and page.is_enabled('#saveView')
    assert not errors,errors
    browser.close()
server.shutdown()
