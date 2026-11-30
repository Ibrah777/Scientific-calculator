"use strict";
const assert=require("node:assert/strict");
const {layout}=require("../docs/molecule.js");
const atom=(element,hydrogens)=>({element,hydrogens});
const cases=[
  {atoms:[atom("O",2)],bonds:[]},
  {atoms:[atom("C",3),atom("C",2),atom("O",1)],bonds:[[0,1,1],[1,2,1]]},
  {atoms:Array.from({length:6},()=>atom("C",2)),bonds:Array.from({length:6},(_,i)=>[i,(i+1)%6,1])},
  {atoms:[atom("C",1),atom("C",1)],bonds:[[0,1,3]]}
];
for(const model of cases){
  const points=layout(model);
  assert.equal(points.length,model.atoms.length);
  assert.ok(points.every(p=>p.length===2&&p.every(Number.isFinite)));
  assert.equal(JSON.stringify(points),JSON.stringify(layout(model)));
}
assert.throws(()=>layout({atoms:[atom("X",0)],bonds:[]}));
assert.throws(()=>layout({atoms:[atom("C",4)],bonds:[[0,1,1]]}));
console.log("6 contrôles de disposition moléculaire réussis");
