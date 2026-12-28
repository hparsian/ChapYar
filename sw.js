// AI and OCR assets unchanged since v16. Bump this key only when those assets change.
const modelCache='chapyar-16';
const key='chapyar-31', assets=['./','./app.webmanifest','./192.png','./512.png','./fonts/Vazirmatn.ttf'];
self.oninstall=e=>e.waitUntil(caches.open(key).then(c=>c.addAll(assets)).then(()=>self.skipWaiting()));
self.onactivate=e=>e.waitUntil(self.clients.claim());
self.onfetch=e=>{
 const req=e.request,url=new URL(req.url),base=self.registration.scope;
 if(req.method!=='GET'||!req.url.startsWith(base))return;
 if(url.href.startsWith(base+'ocr/')||url.href.startsWith(base+'ai/')){
  e.respondWith((async()=>{let c=await caches.open(modelCache),cached=await c.match(req);if(cached)return cached;
   let r=await fetch(req);if(r.ok)await c.put(req,r.clone()).catch(()=>{});return r})());return
 }
 url.search='';
 if(url.href===base+'index.html')url.href=base;
 if(assets.some(a=>new URL(a,base).href===url.href))e.respondWith(loadShell(req,url.href))
}

async function loadShell(req,href){
 const cached=await caches.match(href,{cacheName:key});
 if(!cached)return fetch(req);
 // Static assets ship with this worker. Check for newer HTML when reachable.
 if(href!==self.registration.scope)return cached;
 const controller=new AbortController();
 const timer=setTimeout(()=>controller.abort(),4000);
 try{
  const response=await fetch(req,{signal:controller.signal});
  return response.status>=500||response.status===408||response.status===429?cached:response;
 }catch{return cached}
 finally{clearTimeout(timer)}
}
