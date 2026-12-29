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
    import tempfile,base64
    from pathlib import Path
    page.set_default_timeout(12000)
    raw=page.evaluate("""async()=>{
      const c=canvas(320,480),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,320,480);
      g.fillStyle='blue';g.fillText('نمونه ۱۲۳',20,30);
      const reader=new FileReader();
      return new Promise(ok=>{
        reader.onload=()=>ok(reader.result.split(',')[1]);
        reader.readAsDataURL(makePDF([{c},{c}]))
      })
    }""")
    with tempfile.TemporaryDirectory() as root:
        folder=Path(root)/'بایگانی'
        folder.mkdir()
        pdf=folder/'سند ۱۲۳.PDF'
        pdf.write_bytes(base64.b64decode(raw))
        (Path(root)/'test.pdf').write_bytes(pdf.read_bytes())
        (folder/'notes.txt').write_text('test')
        page.click('#devicePDF')
        page.set_input_files('#pdfFolder',root)
        assert page.locator('#pdfList label').count()==2
        page.click('#markPDF')
        page.fill('#pdfSearch','ناموجود')
        assert page.is_disabled('#scanPDF')
        page.fill('#pdfSearch','123 بايگاني')
        assert page.locator('#pdfList label').count()==1
        for w in [320,390,1280]:
            page.set_viewport_size(dict(width=w,height=760))
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth && $('pdfBrowser').scrollWidth<=$('pdfBrowser').clientWidth")
        page.click('#scanPDF')
        page.locator('#thumbs button').nth(1).wait_for()
        assert page.evaluate("pages.length===2 && pages.every(p=>p.name==='سند ۱۲۳.PDF') && !chooser.open")
        page.click('#devicePDF')
        assert not page.locator('#pdfList label').count()
        page.set_input_files('#pdfFiles',[str(pdf),str(Path(root)/'test.pdf')])
        assert page.locator('#pdfList label').count()==2
        page.keyboard.press('Escape')
        assert not errors,errors
    browser.close()
server.shutdown()
