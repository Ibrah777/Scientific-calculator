"use strict";
const {chromium}=require("playwright");
const http=require("node:http"),fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const root=path.resolve(__dirname,"../docs");
const types={".html":"text/html; charset=utf-8",".js":"text/javascript; charset=utf-8",".css":"text/css; charset=utf-8",".py":"text/plain; charset=utf-8",".svg":"image/svg+xml",".webmanifest":"application/manifest+json",".png":"image/png"};
const server=http.createServer((req,res)=>{
  const pathname=new URL(req.url,"http://127.0.0.1").pathname;
  const file=path.resolve(root,"."+ (pathname==="/"?"/index.html":pathname));
  if(!file.startsWith(root+path.sep)){res.writeHead(403);res.end();return}
  fs.readFile(file,(error,data)=>{if(error){res.writeHead(404);res.end();return}res.writeHead(200,{"Content-Type":types[path.extname(file)]||"application/octet-stream"});res.end(data)});
});
(async()=>{
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));const base="http://127.0.0.1:"+server.address().port+"/";
  let browser,context;
  try{
    browser=await chromium.launch({headless:true});context=await browser.newContext({viewport:{width:1280,height:800}});
    const page=await context.newPage();const errors=[];page.on("pageerror",error=>errors.push(String(error)));
    const go=async route=>{await page.goto(base+route);await page.locator("h1").waitFor();};
    await go("studio.html");await page.locator("#studioCommand").waitFor();
    assert.match(await page.locator("#studioCommand").innerText(),/derivative/);
    await page.locator('[data-tab="circuit"]').click();assert.match(await page.locator("#studioCommand").innerText(),/circuit_noeuds\(3,/);
    await page.locator('[data-tab="molecule"]').click();assert.equal(await page.locator("#studioCommand").innerText(),'molecule("CCO")');
    await page.locator("#studioOpen").click();await page.waitForURL(/commande=/);assert.equal(await page.locator("#expression").inputValue(),'molecule("CCO")');
    console.log("OK atelier et transfert de commandes");
    await page.waitForFunction(()=>document.getElementById("status").textContent.includes("Moteur prêt"),null,{timeout:120000});
    await page.locator("#expression").fill("2+3");await page.locator("#submit").click();
    await page.waitForFunction(()=>document.getElementById("result").textContent.includes("5")&&!document.getElementById("submit").disabled,null,{timeout:60000});
    assert.equal(await page.locator("#result .error").count(),0);
    await page.locator("#expression").fill("surface(x*y,x,y,-1,1,-1,1)");await page.locator("#submit").click();
    await page.locator("#graph").waitFor({state:"visible",timeout:60000});
    await page.getByRole("button",{name:"Surface / maillage"}).click();
    console.log("OK moteur Pyodide réel et rendu 3D");
    await go("knowledge.html");await page.locator("#knowledgeSearch").fill("Venus");await page.locator("#knowledgeCategory").selectOption("Astronomie");
    assert.match(await page.locator("#knowledgeResults").innerText(),/Vénus/);
    console.log("OK recherche du référentiel");
    await go("notebook.html");await page.locator("#nbTemplate").click();await page.locator("#nbRun").click();
    await page.waitForFunction(()=>document.getElementById("nbStatus").textContent==="Exécution terminée",null,{timeout:180000});
    assert.match(await page.locator("#nbCells").innerText(),/2880/);
    console.log("OK notebook : variables, calculs et graphique");
    await go("exercices.html");await page.locator("#exSubject").selectOption("Physique");await page.locator("#exType").selectOption("force");
    const question=await page.locator("#exQuestion").innerText(),match=question.match(/de (\d+) kg .* de (\d+) m\/s²/);
    assert.ok(match,question);
    await page.waitForFunction(()=>!document.getElementById("exCheck").disabled,null,{timeout:120000});
    await page.locator("#exAnswer").fill(String(Number(match[1])*Number(match[2])));
    await page.locator("#exCheck").click();await page.waitForFunction(()=>document.getElementById("exFeedback").textContent==="Réponse correcte.",null,{timeout:60000});
    assert.match(await page.locator("#exStats").innerText(),/1 \/ 1/);
    await page.locator("#exReveal").click();await page.locator("#exCorrection").waitFor({state:"visible",timeout:60000});
    console.log("OK entraînement réel : génération, correction et progression");
    await page.setViewportSize({width:390,height:844});await go("studio.html");
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+2),"Débordement horizontal sur mobile");
    await page.evaluate(async()=>{await navigator.serviceWorker.ready});await page.reload();
    await page.waitForFunction(()=>!!navigator.serviceWorker.controller);
    await context.setOffline(true);await page.reload();assert.match(await page.locator("h1").innerText(),/Atelier scientifique/);assert.match(await page.locator("#studioCommand").innerText(),/derivative/);
    await go("knowledge.html");assert.match(await page.locator("h1").innerText(),/Référentiel/);
    await context.setOffline(false);
    assert.deepEqual(errors,[]);
    console.log("OK interface mobile, cache local, aucune erreur JS");
  }finally{if(context)await context.close();if(browser)await browser.close();await new Promise(resolve=>server.close(resolve))}
})().catch(error=>{console.error(error);process.exitCode=1});
