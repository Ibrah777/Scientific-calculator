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

test("27 simulations",()=>assert.equal(Object.keys(models).length,27));
test("Projectile sans frottement : portée analytique",()=>{const r=evaluate("projectile_drag",[25,45,0]);near(r.metrics[0].value,625/9.80665);near(r.series[0].points.at(-1)[1],0)});
test("Projectile : frottement réduit la portée",()=>assert.ok(evaluate("projectile_drag",[25,45,.3]).metrics[0].value<evaluate("projectile_drag",[25,45,0]).metrics[0].value));
test("Collision : conservation de la quantité de mouvement",()=>{for(const e of [0,.5,1]){const r=evaluate("collision",[2,3,6,-2,e]);near(r.metrics[3].value,0);assert.ok(r.metrics[2].value>=0);near(r.metrics[1].value-r.metrics[0].value,e*8)}});
test("Collision élastique : conservation de l'énergie",()=>near(evaluate("collision",[2,3,6,-2,1]).metrics[2].value,0));
test("Collision parfaitement inélastique : vitesse commune",()=>{const m=evaluate("collision",[2,3,6,-2,0]).metrics;near(m[0].value,m[1].value)});
test("Oscillateur : trois régimes",()=>{for(const [b,r] of [[4,"Sous-amorti"],[8,"Critique"],[12,"Sur-amorti"]]){const v=evaluate("amortissement",[1,16,b,.5]);assert.equal(v.metrics[0].value,r);near(v.series[0].points[0][1],.5)}});
test("RLC transitoire : état initial et amortissement",()=>{const r=evaluate("rlc_transient",[20,50,20,5]);near(r.series[0].points[0][1],0);near(r.series[0].points.at(-1)[1],5,1e-3)});
test("Orbite numérique : conservation",()=>{for(const e of [0,.3,.6]){const r=evaluate("orbit_verlet",[10000,e]);assert.ok(r.metrics[3].value<1e-4);assert.ok(r.metrics[4].value<1e-10);near(r.metrics[2].value,10000*(1+e)/(1-e),15);assert.equal(r.equalAxes,true)}});
test("Diffraction : symétrie et maximum central",()=>{const r=evaluate("diffraction",[550,40,200,1]);near(r.series[0].points[150][1],1);near(r.series[0].points[40][1],r.series[0].points[260][1])});
test("Gaz parfait : détente adiabatique refroidit",()=>{const m=evaluate("gaz_compression",[1,300,10,2,1.4]).metrics;near(m[0].value,8.31446261815324*300*Math.log(2));assert.ok(m[1].value<m[0].value);assert.ok(m[2].value<300)});
test("Gaz parfait : compression chauffe et travail négatif",()=>{const m=evaluate("gaz_compression",[1,300,10,.5,1.4]).metrics;assert.ok(m[0].value<0&&m[1].value<0&&m[2].value>300)});
test("Calorimétrie : conservation thermique",()=>{const r=evaluate("calorimetrie",[400,600,80,20,10]);near(r.metrics[0].value,44);for(let i=0;i<301;i++)near(400*r.series[0].points[i][1]+600*r.series[1].points[i][1],44000,1e-7)});
test("Réaction réversible : conservation matière",()=>{const r=evaluate("chimie_reversible",[1,0,.3,.1]);near(r.metrics[1].value,.25);for(let i=0;i<301;i++)near(r.series[0].points[i][1]+r.series[1].points[i][1],1)});
test("Titrage faible : demi-équivalence et équivalence",()=>{const m=evaluate("titrage_faible",[.1,20,4.8,.1,10]).metrics;near(m[1].value,20);near(m[3].value,4.8,.01);assert.ok(m[2].value>7)});
test("Arrhenius : k croît avec T",()=>{const r=evaluate("arrhenius_compare",[50,7,300,340]);assert.ok(r.metrics[2].value>1);assert.ok(r.metrics[4].value<r.metrics[3].value)});
test("Dérive : reproductibilité et bornes",()=>{const v=[50,.5,100,42],a=evaluate("derive_genetique",v);assert.deepEqual(a,evaluate("derive_genetique",v));for(const s of a.series)for(const [,y] of s.points)assert.ok(y>=0&&y<=1);assert.notDeepEqual(a,evaluate("derive_genetique",[50,.5,100,43]))});
test("SIR : conservation des effectifs",()=>{const r=evaluate("sir_sim",[1000,10,.3,.1]);for(let i=0;i<r.series[0].points.length;i++){near(r.series.reduce((a,s)=>a+s.points[i][1],0),1000,1e-7);assert.ok(r.series.every(s=>s.points[i][1]>=0))}});
test("Logistique : convergence des deux côtés de K",()=>{for(const n of [10,200]){const r=evaluate("croissance_logistique",[n,100,.3]);near(r.metrics[0].value,100,.05)}});
const S=require("../docs/lab-scenarios.js");
test("Scénario : validation et aller-retour JSON",()=>{const a=S.create("collision","Choc",[2,3,6,-2,.5],models,evaluate);assert.deepEqual(S.parse(JSON.stringify(a),models,evaluate),a)});
test("Scénario : rejet des paramètres invalides",()=>{assert.throws(()=>S.create("pendule","test",[0,10],models,evaluate));assert.throws(()=>S.parse('{"version":2}',models,evaluate));assert.throws(()=>S.create("__proto__","test",[],models,evaluate))});
test("Scénarios : limite et filtrage",()=>{const a=S.create("pendule","A",[1,10],models,evaluate);assert.equal(S.load(Array(25).fill(a),models,evaluate).length,20);assert.equal(S.load([{},a],models,evaluate).length,1)});
test("Comparaison : deux courbes et CSV",()=>{const a=evaluate("pendule",[1,10]),b=evaluate("pendule",[2,10]),c=S.overlay(a,b);assert.equal(c.series.length,2);assert.equal(c.series[1].reference,true);assert.ok(S.csv(c).includes("Réf. · Angle;"));assert.equal(a.series.length,1)});

console.log(checks+" tests réussis");
