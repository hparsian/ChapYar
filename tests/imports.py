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
    page.set_default_timeout(9000)
    page.uncheck('#edges')
    page.evaluate("""async()=>{
      const c=canvas(360,500),g=c.getContext('2d');
      g.fillStyle='white';g.fillRect(0,0,360,500);
      g.fillStyle='#154691';g.font='22px sans-serif';g.fillText('رسید ۱۲۳',45,110);
      const image=await new Promise(r=>c.toBlob(r));
      const good=new File([image],'01.png');
      const bad=new File(['invalid'],'02.pdf',{type:'application/pdf'});
      const pdf=new File([makePDF([{c},{c}])],'03.pdf',{type:'application/pdf'});
      window.samplePDF=pdf;
      const allocate=canvas;
      window.allocations=[];
      canvas=(w,h)=>{allocations.push([w,h]);return allocate(w,h)};
      try{await load([pdf,bad,good])}finally{canvas=allocate}
    }""")
    assert page.evaluate("pages.map(p=>p.name+':'+p.num)")==['01.png:1','03.pdf:1','03.pdf:2']
    # One full-size source allocation per PDF page, separate from edited output.
    counts=page.evaluate("""()=>{
      const {width:w,height:h}=pages[1].raw;
      return [w,h,allocations.filter(([a,b])=>a===w&&b===h).length]
    }""")
    print(counts)
    assert counts[2]==2
    assert page.evaluate("""pages.slice(1).every(p=>{
      const g=p.raw.getContext('2d'),d=g.getImageData(0,0,p.raw.width,p.raw.height).data;
      return p.raw!==p.c && d[3]===255 && d.some((v,i)=>i%4===0 && v<150)
    })""")
    assert '02.pdf' in page.inner_text('#msg')
    page.evaluate("""()=>{
      const append=appendSource;
      window.discarded=[];
      appendSource=(...args)=>{
        append(...args);
        const p=args[4].at(-1);
        discarded.push(p.raw,p.c)
      };
      const observer=new MutationObserver(()=>{
        if($('loadStatus').textContent.includes('صفحهٔ ۲')){
          observer.disconnect();
          window.stagedLength=pages.length;
          $('stopImport').click()
        }
      });
      observer.observe($('loadStatus'),{childList:true});
      window.jobPromise=load([samplePDF]).finally(()=>{appendSource=append})
    }""")
    page.evaluate("jobPromise")
    assert page.evaluate("stagedLength===3 && pages.length===3 && !busy")
    sizes=page.evaluate('discarded.map(c=>c.width*c.height)')
    print(sizes)
    assert sizes==[0,0]
    assert page.evaluate('pages.every(p=>p.raw.width>0 && p.c.width>0)')
    assert 'متوقف' in page.inner_text('#msg')
    assert not page.is_visible('#loadPanel') and page.is_enabled('#save')
    page.evaluate("load([samplePDF])")
    assert page.evaluate("pages.length===5 && !chooser.open")
    assert not errors,errors
    browser.close()
server.shutdown()
