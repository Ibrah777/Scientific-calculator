"use strict";
const assert=require("node:assert/strict"),M=require("../docs/studio-model.js");
let n=0;function test(label,fn){fn();n++;console.log("OK "+label)}
test("Dérivée",()=>assert.equal(M.math("derivative",{f:"x^2",x:"x",n:"2"}),"derivative(x^2,x,2)"));
test("Intégrale",()=>assert.equal(M.math("integral",{f:"sin(x)",x:"x",a:"0",b:"pi"}),"integrate(sin(x),x,0,pi)"));
test("Matrice",()=>assert.equal(M.math("matrix",{a:"1",b:"2",c:"3",d:"4"}),"det(matrix([[1,2],[3,4]]))"));
test("Variable réservée",()=>assert.throws(()=>M.math("plot",{f:"x",x:"pi",a:"0",b:"1"})));
test("Circuit diviseur",()=>assert.equal(M.circuit(3,[{kind:"Z",a:1,b:2,value:"100"},{kind:"U",a:1,b:0,value:"10"}]),"circuit_noeuds(3,[[1,2,100]],[[1,0,10]],[])"));
test("Circuit alternatif",()=>assert.equal(M.circuit(2,[{kind:"Z",a:1,b:0,value:"2*I"}]),"circuit_noeuds(2,[[1,0,2*I]],[],[])"));
test("Nœud hors limites",()=>assert.throws(()=>M.circuit(2,[{kind:"Z",a:1,b:3,value:"10"}])));
test("Boucle interdite",()=>assert.throws(()=>M.circuit(2,[{kind:"Z",a:1,b:1,value:"10"}])));
test("Éthanol",()=>{const r=M.molecule(["C","C","O"],[[0,1,1],[1,2,1]]);assert.equal(r.smiles,"CCO");assert.equal(r.model.atoms.map(a=>a.hydrogens).join(","),"3,2,1")});
test("Acétone",()=>assert.equal(M.molecule(["C","C","O","C"],[[0,1,1],[1,2,2],[1,3,1]]).smiles,"CC(=O)C"));
test("Cycle",()=>assert.equal(M.molecule(Array(6).fill("C"),Array.from({length:6},(_,i)=>[i,(i+1)%6,1])).smiles,"C1CCCCC1"));
test("Molécule déconnectée",()=>assert.throws(()=>M.molecule(["C","O"],[])));
test("Valence dépassée",()=>assert.throws(()=>M.molecule(["O","C"],[[0,1,3]])));
test("Liaison dupliquée",()=>assert.throws(()=>M.molecule(["C","C"],[[0,1,1],[1,0,1]])));
console.log(n+" tests atelier réussis");
