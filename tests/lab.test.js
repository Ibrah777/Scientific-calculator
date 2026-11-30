"use strict";
const assert=require("node:assert/strict");
const {models,evaluate,ph}=require("../docs/lab-models.js");
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<tol, a+" != "+b);
let checks=0;
function test(name,fn){fn();checks++;console.log("OK "+name)}
for(const [key,m] of Object.entries(models)){
  test(key+" : valeurs par défaut",()=>{const r=evaluate(key,m.params.map(p=>p.value));assert.ok(r.series.length&&r.metrics.length)});
  test(key+" : bornes",()=>{for(const bound of ["min","max"])evaluate(key,m.params.map(p=>p[bound]))});
}
test("pendule : période",()=>near(evaluate("pendule",[1,10]).metrics[0].value,2*Math.PI/Math.sqrt(9.80665)));
test("ressort : énergie",()=>near(evaluate("ressort",[1,20,.2]).metrics[1].value,.4));
test("RC : charge à tau",()=>near(evaluate("circuit",[5,20,5]).series[0].points[60][1],5*(1-Math.exp(-1))));
test("optique : réflexion totale",()=>assert.equal(evaluate("optique",[1.5,1,60]).metrics[0].value,"Réflexion totale"));
test("ondes : opposition de phase",()=>near(evaluate("ondes",[.5,1,180]).metrics[0].value,0));
test("titrage : équivalence",()=>near(ph(.05,.05),7));
test("enzyme : demi-saturation",()=>near(evaluate("enzyme",[10,2,2]).metrics[0].value,5));
test("sélection neutre",()=>near(evaluate("selection",[.5,1,1,1,50]).metrics[0].value,.5));
test("écosystème : équilibre",()=>{const r=evaluate("ecosysteme",[40,24,.6,.5]);for(const [x,y] of r.series[0].points)near(y,40);for(const [x,y] of r.series[1].points)near(y,24)});
test("paramètres invalides",()=>assert.throws(()=>evaluate("pendule",[0,10])));
console.log(checks+" tests réussis");
