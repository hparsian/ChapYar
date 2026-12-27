// AI and OCR assets unchanged since v16. Bump this key only when those assets change.
const modelCache='chapyar-16';
const key='chapyar-19', assets=['./','./app.webmanifest','./192.png','./512.png','./fonts/Vazirmatn.ttf'];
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
 if(assets.some(a=>new URL(a,base).href===url.href))e.respondWith(fetch(req).catch(()=>caches.match(url.href,{cacheName:key})))
}
