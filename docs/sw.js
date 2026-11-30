const CACHE="scientifique-0.9";
const ASSETS=["./","index.html","style.css","app.js","graph.js","worker.js","engine.py","manifest.webmanifest","icon.svg","lab.html","lab.css","lab-models.js","lab.js"];
self.addEventListener("install",event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS))));
self.addEventListener("activate",event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith("scientifique-")&&key!==CACHE)await caches.delete(key);await self.clients.claim()})()));
self.addEventListener("fetch",event=>{
  const url=new URL(event.request.url);
  if(event.request.method!=="GET"||!(url.origin===self.location.origin||url.href.startsWith("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/")))return;
  event.respondWith((async()=>{
    const cache=await caches.open(CACHE),cached=await cache.match(event.request);
    if(cached)return cached;
    const response=await fetch(event.request);
    if(response.ok||response.type==="opaque"){try{await cache.put(event.request,response.clone())}catch{}}
    return response;
  })());
});