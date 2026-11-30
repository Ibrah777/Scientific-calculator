"use strict";
const assert=require("node:assert/strict");
const k=require("../docs/knowledge.js");
const d=require("../docs/knowledge-data.js");
let n=0;function test(name,fn){fn();n++;console.log("OK "+name)}
test("201 fiches uniques",()=>{assert.equal(k.entries.length,201);assert.equal(new Set(k.entries.map(e=>e.id)).size,201)});
test("118 éléments",()=>assert.equal(k.search("","Éléments").length,118));
test("Noms et masses des éléments",()=>{assert.equal(Object.keys(d.elementNames).length,118);assert.equal(Object.keys(d.elementWeights).length,84);assert.equal(d.elementWeights.Zr,"91.222");assert.equal(d.elementWeights.Tc,undefined)});
test("8 planètes",()=>assert.equal(k.search("","Astronomie").length,8));
test("Recherche accentuée",()=>assert.equal(k.search("Venus","Astronomie")[0].title,"Vénus"));
test("Recherche par symbole",()=>assert.equal(k.search("Fe","Éléments")[0].id,"element-Fe"));
test("Constante",()=>assert.equal(k.search("k_B","Constantes")[0].id,"constant-k_B"));
test("Recherche composée",()=>assert.ok(k.search("energie cinetique","Physique").some(e=>e.title==="Énergie cinétique")));
test("Toutes les références et commandes",()=>{for(const e of k.entries){assert.ok(k.sources[e.source][1].startsWith("https://"));assert.ok(e.command.length>0&&e.command.length<=500)}});
test("Aucun résultat",()=>assert.equal(k.search("zzzzzz").length,0));
test("Valeur NASA terrestre",()=>assert.equal(d.planets.find(p=>p[0]==="Terre")[1],"5.97"));
console.log(n+" tests référentiel réussis");
