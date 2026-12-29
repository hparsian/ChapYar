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
    page.evaluate("""()=>{
      for(const [w,h,color] of [[1000,1400,'red'],[200,120,'blue'],[950,1300,'green']]){
        const c=canvas(w,h),g=c.getContext('2d');
        g.fillStyle=color;g.fillRect(0,0,w,h);add(c,color)
      }
      show()
    }""")
    page.click('#save')
    def center():
        return page.evaluate("""()=>{
          const c=$('sheetPreview');
          return Array.from(c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data).slice(0,3)
        }""")
    assert center()==[255,0,0]
    assert page.is_disabled('#sheetBack')
    page.click('#sheetNext')
    assert center()==[0,0,255] and 'این صفحه' in page.inner_text('#sheetWarning')
    page.select_option('#size','A4')
    page.select_option('#margin','15')
    assert center()==[0,0,255]
    page.click('#sheetBack')
    assert '۲' in page.inner_text('#inspectLow')
    page.click('#inspectLow')
    assert page.input_value('#detailPage')=='2'
    assert page.evaluate('document.activeElement===stage && outputBatch.length===3 && sheetIndex===1')
    assert center()==[0,0,255] and '۱ از ۳' in page.inner_text('#sheetWarning')
    for number,color in [('3',[0,128,0]),('1',[255,0,0])]:
        page.click('#inspectLow')
        assert page.input_value('#detailPage')==number and center()==color
        assert page.evaluate('outputBatch.every((p,i)=>p===pages[i])')
    assert not page.is_visible('#inspectLow')
    page.select_option('#detailPage','2')
    page.click('#sheetFit')
    page.focus('#sheetBack')
    page.keyboard.press('ArrowLeft')
    assert center()==[0,128,0] and page.is_disabled('#sheetNext')
    for w,h in [(320,640),(390,844),(1280,800)]:
        page.set_viewport_size({'width':w,'height':h})
        assert page.evaluate("""()=>{
          const c=$('sheetPreview'),r=c.getBoundingClientRect();
          return chooser.scrollWidth<=chooser.clientWidth && Math.abs(r.width/r.height-210/297)<.015
        }""")
    with page.expect_download() as dl:
        page.click('#confirmOutput')
    data=dl.value.path().read_bytes()
    assert data.count(b'/Type /Page ')==3
    assert data.index(b'/Width 1000 ')<data.index(b'/Width 200 ')<data.index(b'/Width 950 ')
    page.click('#send')
    assert center()==[255,0,0]
    page.click('#cancelOutput')
    assert page.evaluate('pages.map(p=>p.turn)')==[0,0,0]
    printed=page.pdf(prefer_css_page_size=True)
    assert printed.count(b'/Type /Page\n')==3
    page.click('#save')
    page.select_option('#size','A5')
    page.select_option('#pageScope','custom')
    for invalid in ['','۰','۴','۳-۲','۲،','۱.۵','۱-۹۹۹۹۹۹۹۹۹۹۹۹۹']:
        page.fill('#pageRange',invalid)
        assert page.is_disabled('#sharePDF') and page.is_disabled('#confirmOutput') and not page.is_visible('#sheetPreview')
    page.fill('#pageRange','۳، ١-١، 3')
    assert center()==[255,0,0]
    page.press('#pageRange','ArrowLeft')
    assert center()==[255,0,0]
    page.click('#sheetNext')
    assert center()==[0,128,0] and page.is_disabled('#sheetNext')
    assert not page.is_visible('#sheetWarning') and not page.is_visible('#inspectLow')
    with page.expect_download() as dl:
        page.click('#confirmOutput')
    data=dl.value.path().read_bytes()
    assert data.count(b'/Type /Page ')==2 and b'/Width 200 ' not in data
    assert data.index(b'/Width 1000 ')<data.index(b'/Width 950 ')
    page.evaluate('''()=>{
      navigator.canShare=()=>true;
      navigator.share=async({files})=>{window.pdfFiles=files}
    }''')
    page.click('#save')
    page.select_option('#size','A5')
    page.select_option('#pageScope','odd')
    page.click('#sharePDF')
    assert page.evaluate("pdfFiles.length===1 && pdfFiles[0].type==='application/pdf'")
    import base64
    shared=page.evaluate('''async()=>new Promise(resolve=>{
      const reader=new FileReader();
      reader.onload=()=>resolve(reader.result.split(',')[1]);
      reader.readAsDataURL(pdfFiles[0])
    })''')
    assert base64.b64decode(shared)==data
    page.evaluate('()=>{navigator.canShare=()=>false}')
    page.click('#save')
    page.click('#sharePDF')
    page.locator('#downloadScan').wait_for()
    assert not page.is_visible('#copyScan') and 'PDF' in page.inner_text('#downloadScan')
    page.keyboard.press('Escape')
    page.click('#send')
    assert page.input_value('#pageScope')=='all'
    page.select_option('#pageScope','odd')
    assert page.evaluate('outputBatch.length===2')
    page.select_option('#pageScope','even')
    assert 'وضوح پایین' in page.locator('#detailPage option').nth(1).inner_text()
    assert '۲' in page.inner_text('#inspectLow')
    page.click('#inspectLow')
    assert page.input_value('#detailPage')=='1' and not page.is_visible('#inspectLow')
    assert page.evaluate('proofSheet.width===200 && proofSheet.height===120')
    assert '۲' in page.inner_text('#flipPage')
    page.click('#flipPage')
    assert page.evaluate('pages.map(p=>p.turn)')==[0,0,0]
    assert page.evaluate('outputBatch.length===1 && outputBatch[0]===pages[1]')
    page.click('#sheetFit')
    assert center()==[0,0,255] and page.is_visible('#sheetWarning')
    assert page.evaluate("$('sheetPreview').width>$('sheetPreview').height")
    page.evaluate('window.print=()=>{}')
    page.click('#confirmOutput')
    assert page.evaluate('pages.map(p=>p.turn)')==[0,2,0]
    printed=page.pdf(prefer_css_page_size=True)
    assert printed.count(b'/Type /Page\n')==1
    assert page.evaluate('pages.length===3 && !printBatch')
    assert page.pdf(prefer_css_page_size=True).count(b'/Type /Page\n')==3
    assert not errors,errors
    browser.close()
server.shutdown()
