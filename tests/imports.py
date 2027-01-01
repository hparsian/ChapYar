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
      const wait=waitForImport;
      waitForImport=(job,read)=>{
        if(job.cancelled){
          window.atTeardown=discarded.map(c=>c.width*c.height);
          window.shutdownStart=performance.now();
          read=read.then(()=>new Promise(()=>{}))
        }
        return wait(job,read)
      };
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
      window.jobPromise=load([samplePDF]).finally(()=>{appendSource=append;waitForImport=wait})
    }""")
    elapsed=page.evaluate("""async()=>{
      await Promise.race([jobPromise,new Promise(resolve=>setTimeout(resolve,5000))])
      return performance.now()-shutdownStart
    }""")
    print(elapsed)
    assert elapsed<1500,elapsed
    assert page.evaluate("stagedLength===3 && pages.length===3 && !busy")
    sizes=page.evaluate('discarded.map(c=>c.width*c.height)')
    print(sizes)
    assert sizes==[0,0]
    assert page.evaluate("window.atTeardown")==[0,0],page.evaluate("window.atTeardown")
    assert page.evaluate('pages.every(p=>p.raw.width>0 && p.c.width>0)')
    assert 'متوقف' in page.inner_text('#msg')
    assert not page.is_visible('#loadPanel') and page.is_enabled('#save')
    page.evaluate("load([samplePDF])")
    assert page.evaluate("pages.length===5 && !chooser.open")
    page.reload()
    stats=page.evaluate(r"""async()=>{
      const c=canvas(200,300),g=c.getContext('2d');
      g.fillStyle='#154691';g.fillRect(0,0,200,300);
      const pdf=makePDF([{c}]);
      const text=new TextDecoder('latin1').decode(await pdf.arrayBuffer());
      const x=Number(text.match(/startxref\s+(\d+)/)[1]),padding=8*1024*1024;
      // Additional unreferenced stream with its own valid cross-reference entry.
      const head='6 0 obj\n<< /Length '+padding+' >>\nstream\n',tail='\nendstream\nendobj\n';
      const trailer=text.slice(x).replace('0 6','0 7').replace('/Size 6','/Size 7')
        .replace('trailer',String(x).padStart(10,'0')+' 00000 n \ntrailer')
        .replace(/startxref\s+\d+/,'startxref '+(x+head.length+padding+tail.length));
      const file=new File([pdf.slice(0,x),head,new Uint8Array(padding),tail,trailer],'large.pdf');
      window.largePDF=file;
      let full=0,bytes=0;
      file.arrayBuffer=()=>{full++;return Blob.prototype.arrayBuffer.call(file)};
      file.slice=(...args)=>{
        const part=Blob.prototype.slice.apply(file,args);bytes+=part.size;return part
      };
      await load([file]);
      return [full,bytes,file.size,pages.length]
    }""")
    print(stats)
    assert stats[0]==0 and 0<stats[1]<stats[2] and stats[3]==1
    assert page.evaluate("""async()=>{
      largePDF.slice=()=>({arrayBuffer:async()=>new ArrayBuffer(0)});
      await load([largePDF]);
      return pages.length===1 && !busy && $('msg').textContent.includes('وارد نشد')
    }""")
    assert page.evaluate("""async()=>{
      largePDF.slice=()=>({arrayBuffer:()=>{
        setTimeout(()=>$('stopImport').click(),0);
        return new Promise(()=>{})
      }});
      await Promise.race([load([largePDF]),new Promise(resolve=>setTimeout(resolve,5000))]);
      return pages.length===1 && !busy && $('msg').textContent.includes('متوقف')
    }""")
    # Accelerate only the import deadline, with an independent test watchdog.
    result=page.evaluate("""async()=>{
      const schedule=window.setTimeout, original=pages[0]
      let reads=0
      largePDF.slice=()=>({arrayBuffer:()=>{reads++;return new Promise(()=>{})}})
      window.setTimeout=(fn,ms,...args)=>schedule(fn,ms===30000?150:ms,...args)
      try{
        await Promise.race([load([largePDF]),new Promise(resolve=>schedule(resolve,2500))])
        return [reads>0,busy,pages.length,original===pages[0],$('msg').textContent.includes('زمان')]
      }finally{window.setTimeout=schedule}
    }""")
    assert result==[True,False,1,True,True],result
    # A provider may revoke access after returning the first range.
    result=page.evaluate("""async()=>{
      const original=pages[0].raw.toDataURL()
      const denied=new File([largePDF],'01.pdf')
      const valid=new File([largePDF],'02.pdf')
      let reads=0
      denied.slice=(...args)=>{
        if(++reads===2)throw new DOMException('revoked','NotReadableError')
        return Blob.prototype.slice.apply(denied,args)
      }
      await load([denied,valid])
      return [reads>=2,!busy,pages.length,pages[0].raw.toDataURL()===original,
              pages[1]?.name,$('msg').textContent.includes('01.pdf')]
    }""")
    assert result==[True,True,2,True,'02.pdf',True],result
    for kind in ('image','pdf'):
        page.reload()
        result=page.evaluate("""async kind=>{
          const file=new File(['test'],kind==='pdf'?'a.pdf':'a.png')
          const revoke=URL.revokeObjectURL.bind(URL)
          let calls=0,released=0
          URL.revokeObjectURL=url=>{released++;revoke(url)}
          const stall=()=>{
            calls++
            setTimeout(()=>$('stopImport').click(),0)
            return new Promise(()=>{})
          }
          if(kind==='pdf')file.arrayBuffer=stall
          else HTMLImageElement.prototype.decode=stall
          await Promise.race([load([file,file]),new Promise(resolve=>setTimeout(resolve,1500))])
          return [calls,released,busy,pages.length,$('msg').textContent.includes('متوقف')]
        }""",kind)
        assert result==[1,int(kind=='image'),False,0,True],(kind,result)
    page.reload()
    result=page.evaluate("""async()=>{
      const c=canvas(240,320)
      const pdf=new File([makePDF([{c}])],'رسید ۱۲')
      const slice=pdf.slice.bind(pdf), reads=[]
      pdf.slice=(a,b)=>{reads.push([a,b]);return slice(a,b)}
      await load([pdf])
      return [reads,pages.length,pages[0]?.name,busy]
    }""")
    assert result==[[[0,5]],1,'رسید ۱۲.pdf',False],result
    assert not errors,errors
    browser.close()
server.shutdown()
