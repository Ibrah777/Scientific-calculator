"use strict";
(()=>{
  const $=id=>document.getElementById(id);
  const install=$("installApp"),update=$("updateApp"),status=$("networkStatus");
  let prompt=null,registration=null,reloading=false,requestedUpdate=false;
  const network=()=>{if(status)status.textContent=navigator.onLine?"En ligne":"Hors connexion"};
  network();window.addEventListener("online",network);window.addEventListener("offline",network);
  window.addEventListener("beforeinstallprompt",event=>{event.preventDefault();prompt=event;if(install)install.hidden=false});
  window.addEventListener("appinstalled",()=>{prompt=null;if(install)install.hidden=true});
  if(install)install.onclick=async()=>{if(!prompt)return;try{await prompt.prompt();await prompt.userChoice}catch{}finally{prompt=null;install.hidden=true}};
  if(!("serviceWorker" in navigator))return;
  navigator.serviceWorker.addEventListener("controllerchange",()=>{if(requestedUpdate&&!reloading){reloading=true;location.reload()}});
  function offer(){if(update&&registration?.waiting)update.hidden=false}
  if(update)update.onclick=()=>{if(!registration?.waiting)return;requestedUpdate=true;update.disabled=true;registration.waiting.postMessage({type:"SKIP_WAITING"})};
  navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).then(reg=>{
    registration=reg;offer();
    reg.addEventListener("updatefound",()=>{const worker=reg.installing;worker?.addEventListener("statechange",()=>{if(worker.state==="installed"&&navigator.serviceWorker.controller)offer()})});
    return reg.update();
  }).catch(()=>{if(status)status.textContent="Cache hors ligne non disponible"});
})();
