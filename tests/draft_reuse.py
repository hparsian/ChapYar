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
    page.add_init_script("""{
      localStorage.setItem('chapyar.pdfPrompt.1','1')
      window.encodes=0
      const original=HTMLCanvasElement.prototype.toBlob
      HTMLCanvasElement.prototype.toBlob=function(...args){
        if(this.width===800 && this.height===1100)encodes++
        return original.apply(this,args)
      }
    }""")
    page.set_default_timeout(15000)
    page.goto(url)
    page.check('#draftOn')
    page.uncheck('#edges')
    saved=page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True)

    def check_save(count):
        saved.wait_for()
        actual=page.evaluate('[encodes,Math.round(performance.now()-window.started)]')
        print('PNG calls, elapsed ms including debounce',actual)
        assert actual[0]==count

    def restore():
        page.reload()
        page.click('#draftRestore')
        page.locator('#thumbs button').nth(7).wait_for()
        assert page.evaluate("""()=>pages.length===8 && pages.every((p,i)=>
          p.raw.getContext('2d').getImageData(10,10,1,1).data[0]===20+i)""")

    page.evaluate("""()=>{
      window.started=performance.now()
      for(let i=0;i<8;i++){
        const c=canvas(800,1100),g=c.getContext('2d')
        g.fillStyle='rgb('+(20+i)+',70,150)'
        g.fillRect(0,0,800,1100)
        g.fillStyle='white'
        g.fillText('فاکتور ۱۲۳۴ '+i,100,100)
        add(c,'sample'+i)
      }
      show()
    }""")
    check_save(8)
    restore()
    page.evaluate("""()=>{
      window.started=performance.now()
      for(const p of pages){p.light=12;paint(p)}
    }""")
    check_save(0)
    page.evaluate("""()=>{
      window.started=performance.now()
      const p=pages[3],c=canvas(800,1100),g=c.getContext('2d')
      g.drawImage(p.raw,0,0)
      g.fillStyle='red'
      g.fillRect(0,0,20,20)
      p.src=c
      paint(p)
    }""")
    check_save(1)
    restore()
    assert page.evaluate("""()=>pages.every(p=>p.light===12) &&
      pages[3].src.getContext('2d').getImageData(10,10,1,1).data[0]===255""")
    assert not errors,errors
    browser.close()
server.shutdown()
