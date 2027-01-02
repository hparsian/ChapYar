"""Touch viewport, real pixel budget and Chromium JS heap snapshots."""
import http.server
import json
from collections import Counter
import os
import shutil
import threading
from playwright.sync_api import sync_playwright

with http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page(has_touch=True,viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("localStorage.setItem('chapyar.pdfPrompt.1','1')")
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.uncheck('#edges')
    assert page.evaluate("matchMedia('(pointer:coarse)').matches")
    session=page.context.new_cdp_session(page)
    def heap():
        session.send('HeapProfiler.collectGarbage')
        return session.send('Runtime.getHeapUsage')['usedSize']
    def heap_by_type():
        # Keep synthetic snapshots in memory and report only aggregate sizes.
        chunks=[]
        def collect(event):
            chunks.append(event['chunk'])
        session.on('HeapProfiler.addHeapSnapshotChunk',collect)
        try:
            session.send('HeapProfiler.takeHeapSnapshot')
        finally:
            session.remove_listener('HeapProfiler.addHeapSnapshotChunk',collect)
        data=json.loads(''.join(chunks))
        meta=data['snapshot']['meta']
        fields=meta['node_fields']
        kind=fields.index('type')
        size=fields.index('self_size')
        names=meta['node_types'][kind]
        nodes=data['nodes']
        totals=Counter()
        for i in range(0,len(nodes),len(fields)):
            totals[names[nodes[i+kind]]]+=nodes[i+size]
        return dict(totals)

    before=heap()
    batch="""async()=>{
      const c=canvas(600,800),g=c.getContext('2d')
      const files=[]
      for(let i=0;i<24;i++){
        g.fillStyle='white';g.fillRect(0,0,600,800)
        g.fillStyle='blue';g.font='24px sans-serif';g.fillText('رسید ۱۲۳ / '+i,40,80)
        files.push(new File([await new Promise(r=>c.toBlob(r))],String(10+i)+'.png',{type:'image/png'}))
      }
      const first=await files[0].arrayBuffer()
      files.push(new File([makePDF([{c},{c},{c}])],'40.pdf',{type:'application/pdf'}),
                 new File([first],'50.png',{type:'image/png'}))
      await load(files)
      return [pages.map(p=>p.name),busy,$('msg').textContent,
              pages[0].raw.toDataURL()===pages.at(-1).raw.toDataURL()]
    }"""
    print('Initial JS heap bytes after GC',before)
    cycles=int(os.environ.get('CHAPYAR_CYCLES','3'))
    assert cycles>0
    for cycle in range(cycles):
        result=page.evaluate(batch)
        assert result[0]==[f'{i}.png' for i in range(10,34)]+['50.png'],result
        assert not result[1] and '40.pdf' in result[2] and result[3],result
        loaded=heap()
        page.evaluate("""()=>{
          window.sources=pages.map(p=>new WeakRef(p.raw))
          window.related=pages.flatMap(p=>[p,p.src,p.c].map(v=>new WeakRef(v)))
        }""")
        if cycle==0:
            page.once('dialog',lambda d:d.dismiss())
            page.evaluate("$('clear').click()")
            assert page.evaluate("pages.length===25 && pages.every((p,i)=>sources[i].deref()===p.raw)")
        page.once('dialog',lambda d:d.accept())
        page.evaluate("$('clear').click()")
        assert page.evaluate("pages.length===0 && !busy")
        # Let pending paint callbacks finish before probing weak references.
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
        cleared=heap()
        retained=page.evaluate("sources.filter(ref=>ref.deref()).length")
        print('Loaded, cleared JS bytes and retained sources',loaded,cleared,retained)
        assert retained==0
        assert page.evaluate("related.every(ref=>!ref.deref())")
        counters=session.send('Memory.getDOMCounters')
        if cycle==0:
            baseline=counters['nodes']
        # Allow small transient DOM changes, never a whole batch of stale images.
        assert counters['nodes'] < baseline+25,counters
        print('After clear',counters,
              session.send('Runtime.getHeapUsage')['backingStorageSize'])
        if os.getenv('CHAPYAR_PROFILE')=='1' and cycle in (0,cycles//2,cycles-1):
            print('Heap self bytes',cycle+1,heap_by_type())
    assert not errors,errors
    browser.close()
    server.shutdown()
