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
    page.set_default_timeout(7000)
    page.evaluate("""()=>{
      const c=canvas(480,640),g=c.getContext('2d');
      g.fillStyle='#eee';g.fillRect(0,0,480,640);
      g.fillStyle='#246';g.fillText('رسید ۱۲۳',100,120);
      setInterval(()=>g.fillRect(5,5,1,1),70);
      window.attempts=0;window.streams=[];
      navigator.mediaDevices.getUserMedia=async opts=>{
        if(opts.audio!==false)throw Error('audio');
        if(!attempts++)throw new DOMException('denied','NotAllowedError');
        let media=c.captureStream(10);media.getVideoTracks()[0].getCapabilities=()=>({torch:true});streams.push(media);return media
      }
    }""")
    page.click('#cam')
    page.wait_for_selector('#reconnect')
    assert 'اجازه' in page.inner_text('#hint') and page.is_disabled('#snap')
    page.check('#batchScan')
    page.click('#reconnect')
    page.wait_for_selector('#snap:enabled')
    # Stable preview dimensions must not reset the canvas on every frame.
    page.wait_for_function("()=>overlay.height===520")
    page.evaluate("""()=>{
      window.resizes=0;window.draws=0;
      const ctx=overlay.getContext("2d"), draw=ctx.drawImage;
      ctx.drawImage=function(...args){draws++;return draw.apply(this,args)};
      window.sizesObserver=new MutationObserver(records=>resizes+=records.length);
      sizesObserver.observe(overlay,{attributeFilter:["width","height"]})
    }""")
    page.wait_for_function("()=>draws>=3")
    resets=page.evaluate("()=>{sizesObserver.disconnect();delete overlay.getContext('2d').drawImage;return resizes}")
    print("preview dimension writes",resets)
    assert resets==0
    assert page.evaluate("""()=>{
      const allocate=canvas;
      window.framesAllocated=0;
      const edges=$("edges").checked;$("edges").checked=false;
      canvas=(w,h)=>{
        if(w===video.videoWidth && h===video.videoHeight)framesAllocated++;
        return allocate(w,h)
      };
      $('snap').click();
      canvas=allocate;$("edges").checked=edges;
      $('snap').click();
      captureFrame();
      return $('snap').disabled && pages.length===1
    }""")
    page.wait_for_selector('#snap:enabled')
    print(page.evaluate('framesAllocated'))
    assert page.evaluate('framesAllocated===1 && pages[0].raw.width===480 && pages[0].raw.height===640')
    assert page.evaluate('capturedStamp===null && pages.length===1')
    page.wait_for_selector('#strip')
    assert page.evaluate('pages.length===1')
    page.evaluate("stream.getVideoTracks()[0].dispatchEvent(new Event('mute'))")
    assert page.is_disabled('#snap')
    page.evaluate('captureFrame()')
    assert page.evaluate('pages.length===1')
    assert page.evaluate("""()=>{
      stream.getVideoTracks()[0].dispatchEvent(new Event('unmute'));
      captureFrame();
      return pages.length===1 && document.getElementById("snap").disabled
    }""")
    page.wait_for_selector('#snap:enabled')
    # Reconnect while the previous camera still has a pending torch request.
    page.evaluate("""()=>{
      const t=stream.getVideoTracks()[0];
      window.torchRequests=0;
      t.applyConstraints=()=>{torchRequests++;return new Promise((resolve,reject)=>window.failOldTorch=reject)};
      $('torch').click();$('torch').click()
    }""")
    page.evaluate("stream.getVideoTracks()[0].dispatchEvent(new Event('ended'))")
    page.wait_for_selector('#reconnect')
    assert page.evaluate("streams[0].getTracks()[0].readyState==='ended' && !video.srcObject")
    page.check('#automatic')
    page.click('#reconnect')
    page.wait_for_selector('#snap:enabled')
    assert page.evaluate('waitingPage && pages.length===1')
    page.evaluate("failOldTorch()")
    assert page.is_visible("#torch") and page.is_enabled("#torch")
    assert page.evaluate("torchRequests===1")
    # Fail one preview read after the first page and resume the same batch.
    page.evaluate("""()=>{
      const ctx=overlay.getContext("2d");
      ctx.drawImage=()=>{delete ctx.drawImage;throw new DOMException("frame unavailable","InvalidStateError")};
      $("snap").click()
    }""")
    page.wait_for_selector("#reconnect",timeout=2000)
    assert page.evaluate("!stream && streams.every(s=>!s.active) && !video.srcObject && pages.length===1")
    page.click("#reconnect")
    page.wait_for_selector("#snap:enabled")
    assert page.evaluate("waitingPage && pages.length===1")
    page.evaluate("""()=>{
      Object.defineProperty(document,'hidden',{value:true,configurable:true});
      document.dispatchEvent(new Event('visibilitychange'))
    }""")
    assert page.evaluate("""!live.open && streams.every(s=>!s.active) && !video.srcObject &&
      !$('mini').getContext('2d').getImageData(0,0,52,58).data.some(Boolean) && pages.length===1""")
    page.evaluate("""()=>{
      delete document.hidden;
      navigator.mediaDevices.getUserMedia=()=>new Promise(resolve=>window.grantLate=resolve)
    }""")
    # A previous permission request can resolve after a new preview starts.
    original=page.evaluate("pages[0].raw.toDataURL()")
    for cycle in range(6):
        page.click('#cam')
        page.evaluate("""()=>{
          window.oldGrant=grantLate;
          Object.defineProperty(document,'hidden',{value:true,configurable:true});
          document.dispatchEvent(new Event('visibilitychange'));
          delete document.hidden;
          document.dispatchEvent(new Event('visibilitychange'));
        }""")
        assert page.evaluate('!live.open && !stream && !video.srcObject')
        page.click('#cam')
        page.evaluate("""()=>{
          window.feed=canvas(320,320);
          window.currentFeed=feed.captureStream(5);
          grantLate(currentFeed);
          feed.getContext('2d').fillRect(0,0,320,320);
        }""")
        page.wait_for_selector('#snap:enabled')
        assert page.evaluate("""async()=>{
          const stale=canvas(320,320).captureStream(1);
          oldGrant(stale);
          await new Promise(resolve=>setTimeout(resolve,50));
          return !stale.active && currentFeed.active && stream===currentFeed &&
            video.srcObject===currentFeed && live.open && !$('snap').disabled
        }""")
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        assert page.evaluate('!currentFeed.active && !stream && !video.srcObject && !live.open')
        assert page.evaluate('pages.length===1 && pages[0].raw.toDataURL()')==original
    page.click('#cam')
    page.keyboard.press('Escape')
    page.wait_for_selector('#live',state='hidden')
    assert page.evaluate("""async()=>{
      const late=canvas(320,320).captureStream(1);
      grantLate(late);
      await new Promise(resolve=>setTimeout(resolve,100));
      return !late.active && !video.srcObject && !stream && pages.length===1
    }""")
    page.evaluate("""()=>{
      const schedule=window.setTimeout;
      window.setTimeout=(fn,ms,...a)=>schedule(fn,ms===20000?100:ms,...a);
    }""")
    page.click('#cam')
    page.wait_for_selector('#reconnect')
    assert not page.is_visible('#stage') and 'پاسخی نداد' in page.inner_text('#hint')
    assert page.evaluate("""async()=>{
      const late=canvas(320,320).captureStream(1);
      grantLate(late);
      await new Promise(resolve=>setTimeout(resolve,100));
      return !late.active && !stream && pages.length===1
    }""")
    page.keyboard.press('Escape')
    page.evaluate('''()=>{
      navigator.mediaDevices.getUserMedia=async()=>{
        const c=canvas(320,320);
        return window.stalled=c.captureStream(5)
      };
      video.play=()=>new Promise(resolve=>window.resumeOld=resolve)
    }''')
    page.click('#cam')
    page.wait_for_selector('#reconnect',timeout=13000)
    assert 'خاموش' in page.inner_text('#hint')
    assert page.evaluate('!stalled.active && !stream && !video.srcObject && pages.length===1')
    page.evaluate('''()=>{
      delete video.play;
      navigator.mediaDevices.getUserMedia=async()=>{
        const c=canvas(320,320);
        const media=c.captureStream(5);
        setInterval(()=>c.getContext('2d').fillRect(0,0,1,1),100);
        return media
      }
    }''')
    page.click('#reconnect')
    page.wait_for_selector('#snap:enabled')
    page.evaluate('resumeOld()')
    assert page.evaluate('stream.active && video.srcObject===stream && pages.length===1')
    page.keyboard.press('Escape')
    page.click('#cam')
    page.wait_for_selector('#snap:enabled')
    page.evaluate('''()=>{
      window.frozen=stream;
      video.pause()
    }''')
    page.wait_for_selector('#reconnect',timeout=6000)
    assert 'ثابت ماند' in page.inner_text('#hint')
    assert page.evaluate('!frozen.active && !video.srcObject && pages.length===1 && frameCallback===null')
    page.evaluate('captureFrame()')
    assert page.evaluate('pages.length===1')
    page.keyboard.press('Escape')
    page.evaluate("""()=>{
      navigator.mediaDevices.getUserMedia=async()=>{
        const ended=canvas(320,320).captureStream(1);
        ended.getVideoTracks()[0].stop();
        return ended
      }
    }""")
    page.click("#cam")
    page.wait_for_selector("#reconnect",timeout=1500)
    assert page.evaluate("!video.srcObject && !stream && pages.length===1")
    assert "قطع شد" in page.inner_text("#hint")
    assert not errors,errors
    browser.close()
server.shutdown()
