"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),vm=require("node:vm");
const root=path.join(__dirname,"..","docs");
const read=name=>fs.readFileSync(path.join(root,name),"utf8");
const manifest=JSON.parse(read("manifest.webmanifest"));
const pages=["index.html","lab.html","guide.html","knowledge.html","notebook.html","studio.html","exercices.html"];
const js=["app.js","worker.js","graph.js","lab-advanced.js","lab-scenarios.js","lab-models.js","lab.js","sw.js","pwa.js","molecule.js","knowledge-data.js","knowledge.js","knowledge-ui.js","notebook-model.js","notebook.js","studio-model.js","studio.js","exercise-model.js","exercise.js"];
let checks=0;
function test(name,fn){fn();checks++;console.log("OK "+name)}
for(const name of js)test("Syntaxe "+name,()=>new vm.Script(read(name),{filename:name}));
for(const name of pages)test("Liens locaux "+name,()=>{
  const html=read(name);
  for(const [,link] of html.matchAll(/(?:src|href)="([^"]+)"/g)){
    if(/^(https?:|#)/.test(link))continue;
    assert.ok(fs.existsSync(path.resolve(root,link)),name+" : "+link);
  }
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,new Set(ids).size);
});
test("Manifeste",()=>{assert.equal(manifest.display,"standalone");for(const i of manifest.icons)assert.ok(fs.existsSync(path.resolve(root,i.src)));for(const i of manifest.shortcuts)assert.ok(fs.existsSync(path.resolve(root,i.url)))});
test("Cache hors ligne",()=>{const assets=JSON.parse(read("sw.js").match(/const ASSETS=(\[[^;]+\]);/)[1]);for(const f of assets)assert.ok(fs.existsSync(path.resolve(root,f)));for(const f of [...pages,...js.filter(f=>f!=="sw.js")])assert.ok(assets.includes(f));});
test("Contrôles communs",()=>{for(const p of pages)for(const id of ["installApp","updateApp","networkStatus"])assert.ok(read(p).includes('id="'+id+'"'))});
test("Contrôles calculatrice",()=>{for(const id of [...read("app.js").matchAll(/\$\("([^"]+)"\)/g)].map(m=>m[1]))assert.ok(read("index.html").includes('id="'+id+'"'),id)});
test("Contrôles laboratoire",()=>{for(const id of [...read("lab.js").matchAll(/\$\("([^"]+)"\)/g)].map(m=>m[1]))assert.ok(read("lab.html").includes('id="'+id+'"'),id)});
test("Contrôles référentiel",()=>{for(const id of ["knowledgeSearch","knowledgeCategory","knowledgeCount","knowledgeResults","knowledgeMore"])assert.ok(read("knowledge.html").includes('id="'+id+'"'))});
test("Contrôles notebook",()=>{for(const [,id] of read("notebook.js").matchAll(/\$\("([^"]+)"\)/g))assert.ok(read("notebook.html").includes('id="'+id+'"'),id)});
test("Contrôles atelier",()=>{for(const [,id] of read("studio.js").matchAll(/\$\("([^"]+)"\)/g))assert.ok(read("studio.html").includes('id="'+id+'"'),id)});
test("Contrôles entraînement",()=>{for(const [,id] of read("exercise.js").matchAll(/\$\("([^"]+)"\)/g))assert.ok(read("exercices.html").includes('id="'+id+'"'),id)});
test("Modèles de saisie mathématique",()=>{
  const source=read("app.js").split("function insertMathTemplate(")[1].split("\nfunction insertMathKey(")[0];
  const fn=vm.runInThisContext("(function insertMathTemplate("+source+")");
  const check=(...args)=>fn(...args);
  assert.deepEqual(check("x+1",0,3,"sqrt(",")"),{value:"sqrt(x+1)",cursor:8});
  assert.deepEqual(check("2+",2,2,"sqrt(",")"),{value:"2+sqrt()",cursor:7});
  assert.deepEqual(check("x^2",0,3,"derivative(",",x)"),{value:"derivative(x^2,x)",cursor:14});
  assert.equal(check("abc",1,1,"sqrt(",")",5),null);
});
test("Éditeur de matrices",()=>{
  const source=read("app.js").split("function matrixCommand(")[1].split("\nfunction renderMatrixEditor(")[0];
  const fn=vm.runInThisContext("(function matrixCommand("+source+")");
  assert.equal(fn([["1","2"],["3","4"]],"det"),"det(matrix([[1,2],[3,4]]))");
  assert.equal(fn([["1,5","-2/3"]],"rang"),"rang([[1.5,-2/3]])");
  assert.throws(()=>fn([["1","2"]],"inverse"));
  assert.throws(()=>fn([["1/0"]],"matrix"));
  assert.throws(()=>fn([["x"]],"matrix"));
});
test("Géométrie guidée",()=>{
 const source=read("app.js").split("function geometryCommand(")[1].split("\nconst geometryFields")[0];
 const fn=vm.runInThisContext("(function geometryCommand("+source+")");
 assert.equal(fn("distance_points",[0,0,3,4]),"distance_points([0,0],[3,4])");
 assert.equal(fn("cercle",["1,5",0,2]),"cercle([1.5,0],2)");
 assert.equal(fn("rotation2d",[2,0,90]),"rotation2d([2,0],90*pi/180)");
 assert.equal(fn("translation",[1,2,3,4]),"translation([1,2],[3,4])");
 assert.throws(()=>fn("cercle",[0,0,0]));assert.throws(()=>fn("projection",[1,2,0,0]));assert.throws(()=>fn("translation",[1,2,3,"x"]));
});
test("Visibilité des séries et contrôles graphiques",()=>{
 const elements=new Map(),calls={strokes:0};
 const ctx=new Proxy({}, {get:(target,key)=>target[key]??(key==="stroke"?()=>calls.strokes++:()=>{})});
 function node(){return {children:[],attrs:{},style:{},hidden:false,width:800,height:420,getContext:()=>ctx,append(...x){this.children.push(...x)},replaceChildren(...x){this.children=x},setAttribute(k,v){this.attrs[k]=v},addEventListener(){}};}
 const document={getElementById(id){if(!elements.has(id))elements.set(id,node());return elements.get(id)},createElement:()=>node()};
 const graph=vm.runInNewContext(read("graph.js")+"\nGraph",{document,cancelAnimationFrame(){}});
 graph.set({curves:[{label:"A",points:[[0,0],[1,1]]},{label:"B",points:[[0,1],[1,0]]}],markers:[[0,0]]});
 const legend=elements.get("graphLegend"),controls=elements.get("graphControls"),series=legend.children[0],grid=controls.children.find(x=>x.textContent==="Grille"),points=controls.children.find(x=>x.textContent==="Marqueurs");
 assert.equal(series.attrs["aria-pressed"],"true");calls.strokes=0;series.onclick();assert.equal(series.attrs["aria-pressed"],"false");const hidden=calls.strokes;
 calls.strokes=0;series.onclick();assert.equal(calls.strokes,hidden+1);assert.equal(series.attrs["aria-pressed"],"true");
 grid.onclick();points.onclick();assert.equal(grid.attrs["aria-pressed"],"false");assert.equal(points.attrs["aria-pressed"],"false");
 graph.clear();assert.equal(elements.get("graph").hidden,true);
});
console.log(checks+" vérifications interface réussies");
