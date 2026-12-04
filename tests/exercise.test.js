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
const attempt=(id,seed,correct=false)=>({id,seed,correct,date:"2026-01-01"});
test("Révision : variantes exactes, discipline et difficulté",()=>{
 const h=M.loadHistory([attempt("force",5),attempt("derivative",2),attempt("energy",3),attempt("force",5),attempt("force",1,true)]);
 assert.deepEqual(M.reviewQueue(h).map(x=>[x.id,x.seed]),[["force",5],["derivative",2],["energy",3]]);
 assert.deepEqual(M.reviewQueue(h,"Physique",2).map(x=>x.id),["energy"]);
 assert.deepEqual(M.generate(M.reviewQueue(h)[0].id,M.reviewQueue(h)[0].seed),M.generate("force",5));
});
test("Révision : retirer la variante sans réécrire le premier essai",()=>{
 const h=[attempt("force",5),attempt("force",1,true),attempt("force",5)];
 const updated=M.markReviewed(h,"force",5),restored=M.loadHistory(JSON.parse(JSON.stringify(updated)));
 assert.equal(h[0].reviewed,undefined);
 assert.equal(restored[0].reviewed,true);
 assert.deepEqual(M.stats(restored),M.stats(h));
 assert.deepEqual(M.reviewQueue(restored),[]);
 assert.strictEqual(M.markReviewed(updated,"force",5),updated);
 assert.strictEqual(M.markReviewed(updated,"force",1),updated);
 assert.strictEqual(M.markReviewed(updated,"force",0),updated);
});
test("Révision : ignorer les marqueurs non booléens et un ancien échec remplacé",()=>{
 const invalid={...attempt("force",1),reviewed:"true"};
 const h=M.loadHistory([attempt("force",2,true),attempt("force",2),invalid]);
 assert.deepEqual(M.reviewQueue(h),[attempt("force",1)]);
});
test("Mini-série déterministe : cinq exercices filtrés et familles équilibrées",()=>{
 const questions=M.createSeries("Physique",1,42);
 assert.equal(questions.length,5);
 assert.deepEqual(questions,M.createSeries("Physique",1,42));
 assert.ok(questions.every(x=>x.subject==="Physique"&&x.level===1));
 assert.equal(new Set(questions.map(x=>x.id)).size,2);
 assert.ok(questions.every((x,i)=>i===0||x.id!==questions[i-1].id));
 assert.equal(new Set(M.createSeries("Toutes",0,42).map(x=>x.id)).size,5);
});
test("Mini-série avec une seule famille : cinq variantes, et filtres invalides rejetés",()=>{
 const questions=M.createSeries("SVT",1,42);
 assert.equal(new Set(questions.map(x=>x.question)).size,5);
 assert.ok(questions.every(x=>x.id==="frequency"));
 assert.throws(()=>M.createSeries("SVT",4,42));
});
test("Bilan de mini-série : résultats séparés des corrections visibles et des passes",()=>{
 assert.deepEqual(M.seriesTotals(["correct","incorrect","revealed","skipped","skipped"].map(outcome=>({outcome}))),{correct:1,incorrect:1,revealed:1,skipped:2});
});
test("Reprise : variantes exactes, filtres, position et premiers essais",()=>{
 const questions=M.createSeries("Physique",1,42);
 const results=[{title:questions[0].title,outcome:"skipped"},{title:questions[1].title,outcome:"incorrect"}];
 const series={subject:"Physique",level:1,index:1,questions,results};
 const snapshot=M.seriesSnapshot({...series,answer:"non sauvegardée"});
 assert.equal(Object.hasOwn(snapshot,"answer"),false);
 assert.deepEqual(M.loadSeries(JSON.parse(JSON.stringify(snapshot))),series);
});
test("Reprise : ignorer une sauvegarde incomplète ou incohérente",()=>{
 const questions=M.createSeries("SVT",1,42);
 const snapshot=M.seriesSnapshot({subject:"SVT",level:1,index:1,questions,results:[{outcome:"correct"}]});
 assert.equal(M.loadSeries({...snapshot,index:5}),null);
 assert.equal(M.loadSeries({...snapshot,subject:"Physique"}),null);
 assert.equal(M.loadSeries({...snapshot,outcomes:["correct","skipped"]}),null);
 assert.equal(M.loadSeries({...snapshot,questions:[...snapshot.questions.slice(0,4),{id:"inconnu",seed:1}]}),null);
});
test("Dernier bilan : sauvegarde complète, même si le dernier exercice est passé",()=>{
 const questions=M.createSeries("SVT",1,42);
 const results=["correct","incorrect","revealed","skipped","skipped"].map((outcome,i)=>({outcome,title:questions[i].title}));
 const summary={subject:"SVT",level:1,index:4,questions,results};
 const snapshot=M.seriesSnapshot(summary);
 assert.deepEqual(M.loadSeries(snapshot,true),summary);
 assert.equal(M.loadSeries(snapshot),null);
 assert.equal(M.loadSeries({...snapshot,outcomes:snapshot.outcomes.slice(0,4)},true),null);
});
test("Dernier bilan : seules ses variantes non révisées sont proposées",()=>{
 const questions=M.createSeries("SVT",1,42);
 const results=["incorrect","revealed","correct","skipped","skipped"].map(outcome=>({outcome}));
 const h=[attempt("force",5),...questions.map(q=>attempt(q.id,q.seed))];
 const summary={questions,results};
 assert.deepEqual(M.seriesReviewQueue(summary,h).map(x=>x.seed),questions.slice(0,2).map(x=>x.seed));
 assert.deepEqual(M.seriesReviewQueue(summary,M.markReviewed(h,questions[0].id,questions[0].seed)).map(x=>x.seed),[questions[1].seed]);
});
console.log(n+" tests entraînement réussis");
