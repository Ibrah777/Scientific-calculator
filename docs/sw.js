const CACHE="scientifique-shell-6.0-rc.1-series-resume";
const PY_CACHE="scientifique-python-0.27.7";
const CDN="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
const ASSETS=["./","index.html","style.css","app.js","graph.js","molecule.js","worker.js","engine.py","manifest.webmanifest","icon.svg","lab.html","lab.css","lab-advanced.js","lab-scenarios.js","lab-models.js","lab.js","guide.html","notebook.html","notebook.css","notebook-model.js","notebook.js","studio.html","studio.css","studio-model.js","studio.js","exercices.html","exercise.css","exercise-model.js","exercise.js","knowledge.html","knowledge.css","knowledge-data.js","knowledge.js","knowledge-ui.js","pwa.js"];
self.addEventListener("install",event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS.map(path=>new Request(new URL(path,self.registration.scope),{cache:"reload"}))))));
self.addEventListener("message",event=>{if(event.data?.type==="SKIP_WAITING")self.skipWaiting()});
self.addEventListener("activate",event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith("scientifique-")&&key!==CACHE&&key!==PY_CACHE)await caches.delete(key);await self.clients.claim()})()));
self.addEventListener("fetch",event=>{
  const url=new URL(event.request.url),python=url.href.startsWith(CDN),local=url.href.startsWith(self.registration.scope);
  if(event.request.method!=="GET"||(!python&&!local))return;
  event.respondWith((async()=>{
    const cache=await caches.open(python?PY_CACHE:CACHE),cached=await cache.match(event.request);
    if(cached)return cached;
    try{
      const response=await fetch(event.request);
      if(response.ok||response.type==="opaque"){try{await cache.put(event.request,response.clone())}catch{}}
      return response;
    }catch(error){
      if(event.request.mode==="navigate"&&local){
        const fallback=await cache.match(new URL("index.html",self.registration.scope));
        if(fallback)return fallback;
      }
      throw error;
    }
  })());
});