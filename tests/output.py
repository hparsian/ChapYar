"""Run from project root with Python Playwright and Chromium."""
import threading
import http.server
import shutil
from playwright.sync_api import sync_playwright

server = http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page(has_touch=True,viewport={"width":390,"height":844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert not page.is_visible('#choose')
    page.evaluate("""()=>{
      window.calls=0;window.print=()=>window.calls++;
      const c=canvas(500,700),g=c.getContext('2d');g.fillStyle='white';g.fillRect(0,0,500,700);g.fillStyle='red';g.fillRect(0,0,150,210);add(c,'sample');show()
    }""")
    assert not page.is_visible('#size')
    page.click('#send')
    assert page.is_visible('#size') and page.evaluate('calls===0')
    page.locator('#sheetPreview').scroll_into_view_if_needed()
    session=page.context.new_cdp_session(page)
    def pinch(kind,gap=0):
        points=[dict(x=x+d,y=y,id=i) for i,d in enumerate((-gap,gap))] if gap else []
        session.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=points))
    rect=page.locator('#sheetStage').bounding_box()
    x,y=[rect[k]+rect[size]/2 for k,size in [('x','width'),('y','height')]]
    position='[scrollY,chooser.scrollTop,sheetIndex,visualViewport.scale]'
    original=page.evaluate(position)
    pinch('touchStart',20)
    pinch('touchMove',50)
    assert 2.4<page.evaluate('sheetZoom')<2.6
    assert page.evaluate(position)==original
    pinch('touchMove',18)
    pinch('touchEnd')
    assert page.evaluate('sheetZoom===1 && !sheetPinch')
    assert page.evaluate(position)==original
    box=page.locator('#sheetPreview').bounding_box()
    x,y=box['x']+box['width']/2,box['y']+box['height']/2
    page.mouse.move(x,y)
    pos=page.evaluate('[scrollY,chooser.scrollTop]')
    page.mouse.wheel(0,-240)
    page.wait_for_timeout(250)
    assert page.locator('#sheetPreview').bounding_box()['height']>box['height']*1.3
    assert page.evaluate('[scrollY,chooser.scrollTop]')==pos
    start=page.evaluate("$('sheetStage').scrollTop")
    page.mouse.down()
    page.mouse.move(x,y-25)
    page.mouse.up()
    assert page.evaluate("$('sheetStage').scrollTop")>start+15
    page.mouse.wheel(0,300)
    page.wait_for_timeout(250)
    assert abs(page.locator('#sheetPreview').bounding_box()['height']-box['height'])<1
    assert page.evaluate('[scrollY,chooser.scrollTop]')==pos
    page.click('#sheetPlus')
    assert page.evaluate("sheetZoom>1")
    page.click('#sheetFit')
    assert page.evaluate("sheetZoom===1")
    for width in (390,1280):
        page.set_viewport_size({'width':width,'height':844})
        page.focus('#sheetStage')
        for _ in range(5):
            page.keyboard.press('=')
        before=page.evaluate('[stage.scrollLeft,stage.scrollTop,scrollY,chooser.scrollTop,sheetIndex]')
        page.keyboard.press('ArrowRight')
        page.keyboard.press('ArrowDown')
        after=page.evaluate('[stage.scrollLeft,stage.scrollTop,scrollY,chooser.scrollTop,sheetIndex]')
        assert after[0]>before[0] and after[1]>before[1] and after[2:]==before[2:],(before,after)
        page.keyboard.press('-')
        assert page.evaluate('1<sheetZoom && sheetZoom<6')
        page.keyboard.press('0')
        assert page.evaluate('sheetZoom===1 && !stage.scrollLeft && !stage.scrollTop')
    page.set_viewport_size({'width':390,'height':844})
    page.select_option('#size','A3')
    page.click('#cancelOutput')
    page.wait_for_timeout(150)
    assert page.evaluate("calls===0 && $('size').value==='A5'")
    page.keyboard.press('Control+p')
    page.select_option('#size','A4')
    page.select_option('#dirn',index=2)
    assert page.evaluate("""()=>{
      const c=$('sheetPreview'),g=c.getContext('2d');
      const [r,g1,b]=g.getImageData(c.width*.83,c.height*.18,1,1).data;
      return r>180 && g1<100 && b<100
    }""")
    page.click('#confirmOutput')
    assert page.evaluate("calls===1 && W===297 && H===210 && !chooser.open")
    assert page.evaluate("pages[0].c.width===500 && pages[0].c.height===700")
    from PIL import Image
    import subprocess, tempfile, pathlib
    def check_mark(data,mono=False):
        with tempfile.TemporaryDirectory() as folder:
            path=pathlib.Path(folder)/'proof'
            subprocess.run(['pdftoppm','-singlefile','-scale-to','400','-png','-',str(path)],input=data,check=True)
            with Image.open(path.with_suffix('.png')) as im:
                r,g,b=im.convert('RGB').getpixel((int(im.width*.83),int(im.height*.18)))
                if mono:
                    assert 20<r<170 and max(r,g,b)-min(r,g,b)<4,(r,g,b)
                    return
                assert r>180 and g<100 and b<100,(r,g,b)
    check_mark(page.pdf(prefer_css_page_size=True))
    page.click('#save')
    with page.expect_download() as landscape:
        page.click('#confirmOutput')
    check_mark(landscape.value.path().read_bytes())
    for action in ['#send','#save']:
        page.click(action)
        assert page.get_attribute('#mono','aria-pressed')=='false'
        page.click('#mono')
        assert page.evaluate("getComputedStyle($('sheetPreview')).filter==='grayscale(1)'")
        page.click('#mono')
        assert page.evaluate("getComputedStyle($('sheetPreview')).filter==='none'")
        page.click('#mono')
        if action=='#send':
            page.click('#confirmOutput')
            check_mark(page.pdf(prefer_css_page_size=True),True)
        else:
            with page.expect_download() as gray:
                page.click('#confirmOutput')
            check_mark(gray.value.path().read_bytes(),True)
        assert page.evaluate("pages[0].c.getContext('2d').getImageData(55,55,1,1).data[1]<100")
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
    page.click('#save')
    cancelled=page.evaluate("""async()=>{
      const download=downloadFile
      let calls=0
      downloadFile=()=>calls++
      try{
        const done=$('confirmOutput').onclick()
        if(!$('pdfProgress').open)return false
        $('cancelPDF').click()
        await done
        return !calls && pages.length===2 && originals.every((c,i)=>pages[i].c===c)
      }finally{downloadFile=download}
    }""")
    assert cancelled
    page.click('#save')
    with page.expect_download() as retry:
        page.click('#confirmOutput')
    assert retry.value.path().read_bytes().count(b'/Type /Page /Parent')==2
    page.evaluate("window.parents=originals.map(c=>c.parentNode)")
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
    page=browser.new_page(has_touch=True,viewport=dict(width=1280,height=800))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    assert page.is_visible('#install')
    page.evaluate("window.dispatchEvent(new Event('appinstalled'))")
    assert not page.is_visible('#install')
    page.reload()
    assert not page.is_visible('#install')
    page.evaluate("window.dispatchEvent(new Event('beforeinstallprompt'))")
    page.locator('#install').wait_for(state='visible',timeout=3000)
    page.add_init_script("""const realMedia=window.matchMedia.bind(window);
        window.matchMedia=q=>q.includes('display-mode: standalone')?
            {matches:true,addEventListener(){}}:realMedia(q)""")
    page.reload()
    assert not page.is_visible('#install')
    browser.close()
server.shutdown()
