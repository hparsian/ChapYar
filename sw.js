// AI and OCR assets unchanged since v16. Bump this key only when those assets change.
const modelCache='chapyar-16';
const release=51,key='chapyar-'+release, assets=['./','./app.webmanifest','./192.png','./512.png','./fonts/Vazirmatn.ttf','./studio/workspace.css','./studio/workspace.js','./studio/history.js','./studio/differences.js'];
self.oninstall=e=>e.waitUntil((async()=>{
 const base=self.registration.scope,cache=await caches.open(key);
 const html=await fetch(base+'?v='+release,{cache:'no-store'});
 if(!html.ok||!(await html.clone().text()).includes('data-release="'+release+'"'))
  throw Error('Inconsistent release');
 await cache.addAll(assets.slice(1).map(path=>new Request(new URL(path,base),{cache:'reload'})));
 await cache.put(base,html);
 await self.skipWaiting()
})());
self.onactivate=e=>e.waitUntil(self.clients.claim());
self.onmessage=e=>{
 if(e.data==='check-release')e.source?.postMessage({chapyarRelease:release})
};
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
 // Keep the installed shell and worker together. Allow direct links to newer releases.
 if(href!==self.registration.scope)return cached;
 const requested=Number(new URL(req.url).searchParams.get('v'));
 if(!(requested>release))return cached;
 const controller=new AbortController();
 const timer=setTimeout(()=>controller.abort(),4000);
 try{
  const response=await fetch(req,{cache:'no-store',signal:controller.signal});
  return response.status>=500||response.status===408||response.status===429?cached:response;
 }catch{return cached}
 finally{clearTimeout(timer)}
}
