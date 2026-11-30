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
test("RLC : courant à la résonance",()=>{const r=evaluate("rlc_resonance",[20,50,10,5]);near(r.metrics[0].value,1/(2*Math.PI*Math.sqrt(.05*1e-5)));near(r.markers[0][1],.25)});
test("Orbite circulaire : distance constante",()=>{const r=evaluate("orbite_elliptique",[10000,0]);for(const [,v] of r.series[0].points)near(v,10000)});
test("Orbite elliptique : périastre et apoastre",()=>{const r=evaluate("orbite_elliptique",[15000,.2]);near(r.metrics[0].value,12000);near(r.metrics[1].value,18000)});
test("Poiseuille : vitesse nulle à la paroi",()=>{const r=evaluate("tube_laminaire",[2,1,100,5]);near(r.series[0].points[0][1],0);near(r.series[0].points.at(-1)[1],0);near(r.series[0].points[150][1],.02)});
test("Poiseuille : régime non garanti",()=>assert.equal(evaluate("tube_laminaire",[5,.5,500,1]).metrics[3].value,"Non garantie"));
console.log(checks+" tests réussis");
