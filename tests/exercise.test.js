"use strict";
const assert=require("node:assert/strict"),M=require("../docs/exercise-model.js");
if(process.argv.includes("--vectors")){
  const vectors=M.templates.flatMap(t=>[0,1,42,123456789,4294967295].map(seed=>M.generate(t[0],seed)));
  process.stdout.write(JSON.stringify(vectors));process.exit(0);
}
let n=0;function test(label,fn){fn();n++;console.log("OK "+label)}
test("20 familles",()=>assert.equal(M.templates.length,20));
test("4 disciplines",()=>assert.equal(new Set(M.templates.map(t=>t[1])).size,4));
test("Tous les niveaux dans chaque discipline",()=>{for(const subject of new Set(M.templates.map(t=>t[1])))assert.equal(new Set(M.templates.filter(t=>t[1]===subject).map(t=>t[2])).size,3)});
for(const t of M.templates)test(t[3],()=>{
 for(const seed of [0,1,2,42,999,4294967295]){
   const q=M.generate(t[0],seed);
   assert.deepEqual(q,M.generate(t[0],seed));
   assert.ok(q.question.length>0&&q.command.length>0&&q.command.length<=450);
   assert.ok(q.hints.length>0&&q.units.includes(q.unit));
   assert.ok(M.gradeCommand(q,"1",q.unit).startsWith("corriger_exercice("));
 }
});
test("Rejet d'unité non proposée",()=>assert.throws(()=>M.gradeCommand(M.generate("force",1),"2","kg")));
test("Rejet de réponse vide",()=>assert.throws(()=>M.gradeCommand(M.generate("force",1),"","N")));
test("Rejet d'identifiant inconnu",()=>assert.throws(()=>M.generate("inconnu",1)));
test("Historique validé",()=>{const h=M.loadHistory([{id:"force",seed:1,correct:true,date:"2026-01-01"},{id:"bad",seed:1,correct:true,date:"2026-01-01"}]);assert.equal(h.length,1);assert.deepEqual(M.stats(h,"Physique"),{total:1,correct:1});assert.deepEqual(M.stats(h,"SVT"),{total:0,correct:0})});
console.log(n+" tests entraînement réussis");
