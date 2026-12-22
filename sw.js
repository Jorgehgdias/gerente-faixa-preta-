const V="gfp-3",BASE=["./","index.html","app.js","estilo.css","archivo.woff2","icone-192.png","manifest.webmanifest","img/capa.jpg"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(BASE)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url); if(e.request.method!=="GET"||(u.origin!==location.origin&&u.hostname!=="raw.githubusercontent.com")) return;
  const chave=u.origin+u.pathname, guarda=r=>{if(r.ok){const c=r.clone();caches.open(V).then(x=>x.put(chave,c))}return r};
  if(/\.(jpg|png|woff2)$/.test(u.pathname)) e.respondWith(caches.match(chave).then(r=>r||fetch(e.request).then(guarda)));
  else e.respondWith(fetch(e.request,{cache:"no-cache"}).then(guarda).catch(()=>caches.match(chave).then(r=>r||(e.request.mode==="navigate"?caches.match("index.html"):Response.error()))));
});
