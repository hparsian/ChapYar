"""Run from the extracted APK assets directory using Python Playwright and Chromium."""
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
    url='http://127.0.0.1:%s/'%server.server_port
    page.add_init_script("""window.pending=true;window.ChapYarDevice={
        hasIncoming:()=>window.pending,dismissIncoming:()=>window.pending=false
    }""")
    page.goto(url)
    page.set_default_timeout(10000)
    assert not page.is_visible('#pdfBrowser')
    page.evaluate('chapIncoming();chapIncoming()')
    page.click('#incomingShare button:last-of-type')
    assert not page.evaluate('window.pending')
    # A queued share must wait for the current operation and survive duplicate notifications.
    page.evaluate('busy=true;window.pending=true;chapIncoming();chapIncoming()')
    assert page.locator('#incomingShare').count()==1
    assert not page.is_visible('#incomingShare')
    page.evaluate('busy=false')
    page.wait_for_selector('#incomingShare[open]')
    assert page.evaluate('chapBack() && !window.pending')
    assert "فایل اشتراکی دریافت نشد" not in page.inner_text("#msg")
    # Android consumed the URI batch but WebView could not return any files.
    page.evaluate('window.pending=true;chapIncoming()')
    with page.expect_file_chooser() as empty:
        page.click('#incomingShare button:first-of-type')
    page.evaluate('window.pending=false')
    empty.value.set_files([])
    assert not page.is_visible('#incomingShare')
    assert page.evaluate('pages.length===0')
    assert 'دوباره' in page.inner_text('#msg')
    page.evaluate("""()=>{
      const c=canvas(240,320),g=c.getContext('2d')
      g.fillStyle='white';g.fillRect(0,0,240,320)
      add(c,'original');show();window.firstPage=pages[0]
      window.sample=makePDF([{c}])
    }""")
    pdf=bytes(page.evaluate('async()=>Array.from(new Uint8Array(await sample.arrayBuffer()))'))
    png=page.screenshot()
    # Work can start between the picker opening and WebView delivering files.
    page.evaluate('window.pending=true;chapIncoming()')
    with page.expect_file_chooser() as delayed:
        page.click('#incomingShare button:first-of-type')
    page.evaluate("window.pending=false;busy=true;$('msg').textContent=''")
    delayed.value.set_files([dict(name='delayed.png',mimeType='image/png',buffer=png)])
    assert page.evaluate('busy && pages.length===1 && pages[0]===firstPage')
    assert page.locator('#incomingShare').count()==1
    assert not page.is_visible('#incomingShare')
    page.evaluate('busy=false')
    page.click('#incomingShare button:last-of-type')
    assert page.evaluate('pages.length===1 && pages[0]===firstPage')

    def receive(files,count):
        page.evaluate('window.pending=true;chapIncoming()')
        with page.expect_file_chooser() as picker:
            page.click('#incomingShare button:first-of-type')
        assert picker.value.is_multiple()
        assert picker.value.element.get_attribute('accept')=='application/x-chapyar-incoming'
        page.evaluate('window.pending=false')
        picker.value.set_files(files)
        page.locator('#thumbs button').nth(count-1).wait_for()
        page.wait_for_selector('#loadPanel',state='hidden')
        assert page.evaluate('(firstPage===null || pages[0]===firstPage) && pages.length')==count
        assert not page.evaluate('busy')

    # Track attempted transmissions even when the simulated network is offline.
    requests=[]
    def audit(request):
        if request.url.startswith(('http:', 'https:')):
            if request.method!='GET' or not request.url.startswith(url) or 'private-fixture' in request.url:
                requests.append(request.method)
    page.context.on('request',audit)
    page.context.set_offline(True)
    receive([dict(name=f'private-fixture-{i}.png',mimeType='image/png',buffer=png) for i in range(2)],3)
    receive([dict(name='private-fixture.pdf',mimeType='application/pdf',buffer=pdf)],4)
    page.context.set_offline(False)
    assert not requests,requests
    # Some WebViews report cancellation instead of an empty change event.
    page.evaluate("""()=>{
      window.pending=true;chapIncoming();window.pending=false
      document.querySelector("#incomingShare input").dispatchEvent(new Event("cancel",{bubbles:true}))
    }""")
    assert not page.is_visible("#incomingShare")
    assert "فایل اشتراکی دریافت نشد" in page.inner_text("#msg")
    assert page.evaluate("pages.length===4 && pages[0]===firstPage")
    # A failed middle item must not discard earlier pages or block the next share.
    page.evaluate('window.originals=pages.slice()')
    for ext,mime,data in [('png','image/png',png),('pdf','application/pdf',pdf)]:
        before=page.evaluate('pages.length')
        names=[f'{i}.{ext}' for i in (1,2,3)]
        receive([dict(name=name,mimeType=mime,buffer=payload)
                 for name,payload in zip(names,[data,b'broken',data])],before+2)
        assert page.evaluate('pages.slice(-2).map(p=>p.name)')==[names[0],names[2]]
        message=page.inner_text('#msg')
        assert names[1] in message and 'وارد نشد' in message,message
        assert page.evaluate('originals.every((p,i)=>pages[i]===p)')
    receive([dict(name='retry.png',mimeType='image/png',buffer=png)],9)
    assert 'وارد نشد' not in page.inner_text('#msg')
    assert page.evaluate('originals.every((p,i)=>pages[i]===p)')
    # File metadata from the picker may lack both extension and specific MIME.
    page.reload()
    page.evaluate("window.firstPage=null;window.originals=[]")
    for name,mime,data,count in [
        ('رسید ۱۲','application/pdf',pdf,1),
        ('تصویر ۳','application/octet-stream',png,2),
        ('فاکتور ۹','application/octet-stream',pdf,3),
        ('قرارداد ۵','',pdf,4),
    ]:
        receive([dict(name=name,mimeType=mime,buffer=data)],count)
        assert page.evaluate('pages.at(-1).name')==name+('.pdf' if data==pdf else '')
        if count==1:page.evaluate("window.firstPage=pages[0];window.originals=pages.slice()")
        assert page.evaluate('originals.every((p,i)=>pages[i]===p)')
    # A generic binary share is not necessarily a supported document.
    page.evaluate('window.originals=pages.slice()')
    receive([dict(name='01.bin',mimeType='application/octet-stream',buffer=b'not an image or PDF'),
             dict(name='02',mimeType='application/octet-stream',buffer=png)],5)
    assert '01.bin' in page.inner_text('#msg') and 'وارد نشد' in page.inner_text('#msg')
    assert page.evaluate('originals.every((p,i)=>pages[i]===p) && pages[4].name==="02"')
    # Distinct attachments may share the same Persian display name.
    page.reload()
    page.evaluate('window.firstPage=null')
    page.check('#draftOn')
    colors=['red','blue','green']
    attachments=[]
    for color in colors:
        data=page.evaluate("""async color=>{
          const c=canvas(240,320),g=c.getContext('2d')
          g.fillStyle=color;g.fillRect(0,0,240,320)
          const blob=await new Promise(resolve=>c.toBlob(resolve))
          return Array.from(new Uint8Array(await blob.arrayBuffer()))
        }""",color)
        attachments.append(dict(name='رسید ۱۲.png',mimeType='image/png',buffer=bytes(data)))
    receive(attachments,3)
    page.get_by_text('پیش‌نویس روی دستگاه ذخیره شد.',exact=True).wait_for()

    def check_attachments():
        assert page.evaluate('pages.map(p=>p.name)')==['رسید ۱۲.png']*3
        assert page.evaluate("""pages.map(p=>Array.from(
          p.raw.getContext('2d').getImageData(30,40,1,1).data))""")==[
            [255,0,0,255],[0,0,255,255],[0,128,0,255]]

    check_attachments()
    page.reload()
    page.click('#draftRestore')
    page.locator('#thumbs button').nth(2).wait_for()
    check_attachments()
    page.evaluate('window.pending=true;chapIncoming()')
    with page.expect_file_chooser() as queued:
        page.click('#incomingShare button:first-of-type')
    page.evaluate('window.pending=false;busy=true')
    queued.value.set_files([dict(name='queued.png',mimeType='image/png',buffer=png)])
    page.evaluate('window.pending=true;chapIncoming();busy=false')
    page.click('#incomingShare button:first-of-type')
    page.locator('#thumbs button').nth(3).wait_for()
    page.wait_for_selector('#incomingShare[open]')
    assert page.evaluate("pending && pages.length===4 && pages[3].name==='queued.png'")
    page.click('#incomingShare button:last-of-type')
    assert not errors,errors
    browser.close()
server.shutdown()
