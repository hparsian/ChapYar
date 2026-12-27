const key='chapyar-4',assets=['./','./app.webmanifest','./192.png','./512.png'];
self.oninstall=e=>e.waitUntil(caches.open(key).then(c=>c.addAll(assets)));
self.onactivate=e=>e.waitUntil(self.clients.claim());
self.onfetch=e=>{if(e.request.method==='GET'&&assets.some(a=>new URL(a,self.location).href===e.request.url))e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)))}