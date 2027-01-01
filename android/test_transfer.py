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
    page.add_init_script("""window.calls=[];window.ChapYarDevice={check(){calls.push("check")},start(n,t){calls.push(t);return true},append(s){return !!s},share(){calls.push("share")},finish(p){calls.push(p)}}""")
    page.goto(url)
    assert page.is_visible('#pdfBrowser')
    with page.expect_file_chooser() as picker:
        page.click('#chooseFolder')
    assert picker.value.is_multiple()
    assert picker.value.element.get_attribute('accept')=='application/x-chapyar-tree'
    picker.value.set_files([dict(name='سند.PDF',mimeType='application/pdf',buffer=b'%PDF'),dict(name='note.txt',mimeType='text/plain',buffer=b'abc')])
    assert page.locator('#pdfList label').count()==1
    page.keyboard.press('Escape')
    page.reload()
    assert not page.is_visible('#pdfBrowser')
    from pathlib import Path
    from xml.etree import ElementTree
    manifest=ElementTree.parse(Path(__file__).with_name('AndroidManifest.xml'))
    version=manifest.getroot().get('{http://schemas.android.com/apk/res/android}versionName')
    assert page.inner_text('header small')==version.translate(str.maketrans('0123456789.','۰۱۲۳۴۵۶۷۸۹٫'))
    for width in [320,384,420,768]:
        page.set_viewport_size(dict(width=width,height=820))
        assert page.evaluate("""()=>{
          const b=document.getElementById('androidUpdate'),s=getComputedStyle(b);
          return b.offsetHeight>=44 && b.scrollWidth<=b.clientWidth &&
            s.color==='rgb(16, 35, 56)' && s.backgroundColor==='rgb(150, 239, 218)' &&
            document.documentElement.scrollWidth<=innerWidth
        }""")
    page.click('#androidUpdate')
    assert page.evaluate('calls.shift()')=='check'
    page.evaluate("""()=>{
      device.cameraSettings=()=>calls.push('settings');
      navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('denied','NotAllowedError')};
    }""")
    page.click('#cam')
    page.click('#cameraSettings',timeout=4000)
    assert page.evaluate('calls.shift()')=='settings'
    assert not page.is_visible('#stage')
    page.keyboard.press('Escape')
    page.click('#devicePDF')
    assert page.is_visible('#chooseFolder')
    page.keyboard.press('Escape')
    page.evaluate("""()=>{
      readJob={baseline:'',words:[]};readerDialog.showModal();
      resultText.value='نمونه ۱۲۳';readerActions();
      window.confirm=()=>false;
      device.abort=()=>calls.push('abort');
    }""")
    assert page.evaluate('chapBack()&&readerDialog.open&&readJob.dirty')
    for ok in (False,True):
        page.click('#saveText')
        page.wait_for_timeout(200)
        assert page.evaluate('!!pendingSave && readJob.dirty')
        page.evaluate('ok=>chapSaveResult(ok)',ok)
        assert page.evaluate('readJob.dirty')!=ok
    assert page.evaluate('chapBack()&&!readerDialog.open')
    page.evaluate("""async()=>{
      window.alert=()=>{};
      const append=device.append;device.append=()=>false;
      await downloadFile(new Blob(['x']),'failed');
      device.append=append;
      await shareOutputFile(new File(['sample'],'example.pdf',{type:'application/pdf'}),0);
    }""")
    assert page.evaluate('calls')==['text/plain',False,'text/plain',False,'','abort','application/pdf','share']
    # Simulate a WebView with a limited bridge and no Blob.arrayBuffer.
    assert page.evaluate("""async()=>{
      const old=Blob.prototype.arrayBuffer, append=device.append, finish=device.finish;
      const bytes=new Uint8Array(200003);
      for(let i=0;i<bytes.length;i++)bytes[i]=i%251;
      let output='';
      try{
        Blob.prototype.arrayBuffer=undefined;
        device.append=s=>{if(s.length>32768)return false;output+=atob(s);return true};
        device.finish=()=>chapSaveResult(true);
        return await downloadFile(new Blob([bytes],{type:'image/png'}),'scan.png')
          && output.length===bytes.length && bytes.every((b,i)=>b===output.charCodeAt(i));
      }finally{Blob.prototype.arrayBuffer=old;device.append=append;device.finish=finish}
    }""")
    # A cancelled Android picker must never suggest looking in Downloads.
    page.evaluate("""()=>{
      viewing={c:document.createElement('canvas')};
      pages.push(viewing);
    }""")
    for ok in (False,True):
        page.evaluate("()=>{const save=document.getElementById('saveView');save.onclick();save.onclick()}")
        for _ in range(100):
            if page.evaluate('!!pendingSave'): break
            page.wait_for_timeout(20)
        assert page.evaluate('!!pendingSave')
        page.evaluate('ok=>chapSaveResult(ok)',ok)
        assert page.inner_text('#axisHint')==('تصویر ذخیره شد.' if ok else 'تصویر ذخیره نشد.')
    page.evaluate('pages.pop();viewing=null')
    # Simulate stalled reading, then storage exhaustion halfway through a retry.
    assert page.evaluate("""async()=>{
      const original=window.FileReader, timer=window.setTimeout;
      const {append,finish,abort}=device;
      let resets=0, stopped=0, count=0, received=0;
      const file=new Blob([new Uint8Array(8388611)],{type:'image/png'});
      try{
        device.abort=()=>resets++;
        device.finish=()=>chapSaveResult(true);
        window.FileReader=class{readAsDataURL(){} abort(){stopped++}};
        window.setTimeout=(fn,ms)=>timer(fn,ms===30000?5:ms);
        const result=await Promise.race([downloadFile(file,'scan.png'),
          new Promise(resolve=>timer(()=>resolve('stuck'),500))]);
        if(result!==false||resets!==1||stopped!==1)return false;
        window.FileReader=original;window.setTimeout=timer;
        device.append=()=>++count!==171;
        if(await downloadFile(file,'scan.png')!==false||resets!==2||pendingSave)return false;
        device.append=s=>{received+=atob(s).length;return true};
        return await downloadFile(file,'scan.png') && received===file.size && !pendingSave;
      }finally{
        window.FileReader=original;window.setTimeout=timer;
        Object.assign(device,{append,finish,abort});
      }
    }""")
    # Verify that native diagnostics never receive exception text or file names.
    page.evaluate("""()=>{
      window.eventsSent=[];
      device.webFailure=(...args)=>eventsSent.push(args);
      device.feedback=()=>eventsSent.push('preview');
      window.dispatchEvent(new ErrorEvent('error',{message:'private-document.pdf'}));
      window.dispatchEvent(new Event('unhandledrejection'));
    }""")
    page.get_by_text('گزارش اشکال',exact=True).click()
    assert page.evaluate('eventsSent')==[[False],[True],'preview']
    assert not errors,errors
    browser.close()
server.shutdown()
