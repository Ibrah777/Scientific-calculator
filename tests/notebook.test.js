"use strict";
const assert=require("node:assert/strict"),M=require("../docs/notebook-model.js");
let n=0;function test(name,fn){fn();n++;console.log("OK "+name)}
test("Projet initial",()=>{const p=M.project();assert.equal(p.version,1);assert.equal(p.cells.length,2)});
test("Validation aller-retour",()=>{const p=M.project("Physique","Physique");assert.equal(JSON.stringify(M.validate(JSON.parse(JSON.stringify(p)))),JSON.stringify(p))});
test("Import sans écrasement",()=>{const p=M.project(),q=M.importText(JSON.stringify(p));assert.ok(q.id!==p.id);assert.equal(q.cells[0].source,p.cells[0].source)});
test("Import invalide",()=>assert.throws(()=>M.importText('{"version":2}')));
test("Cellule trop longue",()=>{const p=M.project();p.cells=[M.cell("calc","x".repeat(501))];assert.throws(()=>M.validate(p))});
test("Limite de cellules",()=>{const p=M.project();p.cells=Array.from({length:61},()=>M.cell());assert.throws(()=>M.validate(p))});
test("Identifiants uniques",()=>{const p=M.project();p.cells[1].id=p.cells[0].id;const q=M.validate(p);assert.ok(q.cells[0].id!==q.cells[1].id)});
test("Ordre d'exécution",()=>{const p=M.project();p.cells=[M.cell("calc","a:=2"),M.cell("text","note"),M.cell("calc","a*3"),M.cell("calc","")];assert.equal(M.execution(p).map(c=>c.source).join(","),"a:=2,a*3");assert.equal(M.execution(p,p.cells[0].id).length,1)});
test("Déplacement",()=>{const p=M.project();const id=p.cells[1].id;assert.ok(M.move(p,id,-1));assert.equal(p.cells[0].id,id);assert.equal(M.move(p,id,-1),false)});
test("Rapport",()=>{const p=M.project();p.cells=[M.cell("calc","1+1")];assert.ok(M.report(p,{[p.cells[0].id]:{text:"2",steps:["Addition"]}}).includes("Résultat : 2"));assert.ok(M.report(p,{}).includes("Non exécuté"))});
test("Import ne conserve pas les résultats arbitraires",()=>{const p=M.project();p.cells[0].result={text:"faux"};assert.equal(M.validate(p).cells[0].result,undefined)});
console.log(n+" tests notebook réussis");
