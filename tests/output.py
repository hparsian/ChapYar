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
    page.evaluate("""()=>{
      window.calls=0;window.print=()=>window.calls++;
      add(canvas(500,700),'sample');show()
    }""")
    assert not page.is_visible('#size')
    page.click('#send')
    assert page.is_visible('#size') and page.evaluate('calls===0')
    page.select_option('#size','A3')
    page.click('#cancelOutput')
    page.wait_for_timeout(150)
    assert page.evaluate("calls===0 && $('size').value==='A5'")
    page.keyboard.press('Control+p')
    page.select_option('#size','A4')
    page.select_option('#dirn',index=2)
    page.click('#confirmOutput')
    assert page.evaluate("calls===1 && W===297 && H===210 && !chooser.open")
    page.click('#save')
    page.select_option('#size','A5')
    page.select_option('#dirn',index=1)
    with page.expect_download() as download:
        page.click('#confirmOutput')
    data=download.value.path().read_bytes()
    dims=data.split(b'/MediaBox [0 0 ')[1].split(b']')[0].split()
    assert [round(float(x)*25.4/72) for x in dims]==[148,210]
    page.evaluate("""()=>{
      add(canvas(700,500),'second');show();
      window.originals=pages.map(p=>p.c);
      originals.forEach((c,i)=>{const ctx=c.getContext("2d");ctx.fillStyle=i?"blue":"red";ctx.fillRect(15,15,120,90)})
      window.parents=originals.map(c=>c.parentNode)
    }""")
    page.emulate_media(media='print')
    for _ in range(2):
        page.evaluate('onbeforeprint();onbeforeprint()')
        assert page.evaluate("""()=>{
          const sheets=document.querySelectorAll('#paper canvas');
          return sheets.length===2 && originals.every((c,i)=>sheets[i]===c &&
            Math.abs(c.getBoundingClientRect().width-(W-2*M)*96/25.4)<1)
        }""")
        page.evaluate('onafterprint()')
        assert page.evaluate("originals.every((c,i)=>c.parentNode===parents[i]) && !$('paper').childElementCount")
    page.emulate_media(media=None)
    printed=page.pdf(prefer_css_page_size=True)
    assert printed.count(b'/Type /Page\n')==2
    assert printed.count(b"/Subtype /Image")>=2
    assert page.locator('#grid section canvas').count()==2
    assert not errors,errors
    browser.close()
server.shutdown()
