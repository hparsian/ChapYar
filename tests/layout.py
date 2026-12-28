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
    page.set_default_timeout(8000)
    page.uncheck('#edges')
    page.select_option('#mode',index=2)
    from PIL import Image
    from pathlib import Path
    import subprocess, tempfile
    page.evaluate("""()=>{
      for(const color of ['red','blue','lime','yellow','purple']){
        const c=canvas(400,600),g=c.getContext('2d');
        g.fillStyle=color;g.fillRect(0,0,400,600);add(c,color)
      }
      show();window.print=()=>{}
    }""")
    colors=[(255,0,0),(0,0,255),(0,255,0),(255,255,0),(128,0,128)]
    def check(rgb,idx):
        expected=colors[idx] if idx<len(colors) else (255,255,255)
        assert max(abs(a-b) for a,b in zip(rgb,expected))<10,(idx,rgb)
    def verify(data,centers):
        with tempfile.TemporaryDirectory() as folder:
            stem=Path(folder)/'sheet'
            subprocess.run(['pdftoppm','-scale-to','400','-png','-',str(stem)],input=data,check=True)
            files=sorted(Path(folder).glob('sheet*.png'))
            assert len(files)==(5+len(centers)-1)//len(centers),len(files)
            for i,path in enumerate(files):
                with Image.open(path) as im:
                    for j,(x,y) in enumerate(centers):
                        check(im.getpixel((int(x*im.width),int(y*im.height))),i*len(centers)+j)
    for count,centers in [('2',[(.75,.5),(.25,.5)]),('4',[(.75,.25),(.25,.25),(.75,.75),(.25,.75)])]:
        for action in ['#save','#send']:
            page.click(action)
            assert page.input_value('#perSheet')=='1'
            page.select_option('#perSheet',count)
            for i in range((5+len(centers)-1)//len(centers)):
                if i: page.click('#sheetNext')
                values=page.evaluate("""points=>points.map(([x,y])=>{
                  const c=$('sheetPreview');return Array.from(c.getContext('2d').getImageData(c.width*x,c.height*y,1,1).data)
                })""",centers)
                for j,v in enumerate(values): check(v,i*len(centers)+j)
            assert page.is_disabled('#sheetNext')
            if action=='#save':
                with page.expect_download() as dl:
                    page.click('#confirmOutput')
                data=dl.value.path().read_bytes()
                assert data.count(b'/Subtype /Image')==5
            else:
                page.click('#confirmOutput')
                data=page.pdf(prefer_css_page_size=True)
            verify(data,centers)
            assert page.locator('#grid section canvas').count()==5
    page.click('#save')
    page.select_option('#perSheet','2')
    page.select_option('#pageScope','odd')
    assert page.evaluate('outputBatch.length===3')
    page.select_option('#dirn',index=1)
    page.click('#sheetNext')
    assert page.is_disabled('#sheetNext')
    page.click('#cancelOutput')
    page.click('#save')
    page.select_option('#perSheet','2')
    page.select_option('#pageScope','odd')
    assert page.locator('#detailPage option').count()==4
    page.select_option('#detailPage','3')
    assert page.evaluate("sheetIndex===1 && proofSheet.width===400 && proofSheet.height===600")
    assert 'صفحهٔ ۵' in page.inner_text('#sheetInfo')
    assert page.evaluate("proofSheet.getContext('2d').getImageData(30,30,1,1).data[0]===128")
    page.click('#sheetPlus')
    assert page.evaluate("chooser.scrollWidth<=chooser.clientWidth")
    page.click('#sheetFit')
    assert page.evaluate("sheetIndex===1 && proofSheet.width===1440")
    page.select_option('#detailPage','2')
    with page.expect_download() as chosen:
        page.click('#confirmOutput')
    selected=chosen.value.path().read_bytes()
    assert selected.count(b'/Type /Page ')==2 and selected.count(b'/Subtype /Image')==3
    page.wait_for_timeout(120)
    assert page.evaluate('proofSheet.width===1 && pages.length===5')
    assert not errors,errors
    browser.close()
server.shutdown()
