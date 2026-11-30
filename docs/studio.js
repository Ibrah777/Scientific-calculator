"use strict";
(()=>{
const M=StudioModel,$=id=>document.getElementById(id),el=(tag,value)=>{const a=document.createElement(tag);if(value!==undefined)a.textContent=String(value);return a};
let tab="math",values={},rows=[],atoms=[],bonds=[],command="";
const btn=(label,fn)=>{const b=el("button",label);b.type="button";b.className="secondary";b.onclick=fn;return b};
function select(options,value,label,onchange){const e=el("select");e.setAttribute("aria-label",label);for(const [v,t] of options){const o=el("option",t);o.value=v;e.append(o)}e.value=value;e.onchange=()=>onchange(e.value);return e}
function update(){
  try{
    command=tab==="math"?M.math($("mathType").value,values):tab==="circuit"?M.circuit(Number($("nodeCount").value),rows):M.molecule(atoms,bonds).command;
    $("studioError").textContent="";$("studioCommand").textContent=command;$("studioOpen").href="index.html?commande="+encodeURIComponent(command);$("studioOpen").removeAttribute("aria-disabled");$("studioCopy").disabled=false;
  }catch(e){command="";$("studioError").textContent=e.message;$("studioCommand").textContent="";$("studioOpen").removeAttribute("href");$("studioOpen").setAttribute("aria-disabled","true");$("studioCopy").disabled=true}
}
for(const [key,t] of Object.entries(M.templates)){const o=el("option",t.label);o.value=key;$("mathType").append(o)}
function mathFields(){const t=M.templates[$("mathType").value];values={};$("mathFields").replaceChildren(...t.fields.map(([key,label,initial])=>{values[key]=initial;const wrap=el("label",label),input=el("input");input.value=initial;input.maxLength=150;input.spellcheck=false;input.oninput=()=>{values[key]=input.value;update()};wrap.append(input);return wrap}));update()}
$("mathType").onchange=mathFields;
const ns="http://www.w3.org/2000/svg";
function svg(tag,attrs={},label){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(label!==undefined)e.textContent=label;return e}
function circuitDiagram(){
  const n=Number($("nodeCount").value),root=$("circuitDiagram");root.replaceChildren();if(!Number.isInteger(n)||n<2||n>8)return;
  // Schematic connectivity diagram, not a standardized circuit drawing.
  const h=100+rows.length*32,width=620,dx=520/(n-1),x=i=>50+i*dx;
  const g=svg("svg",{viewBox:"0 0 "+width+" "+h,role:"img","aria-label":"Schéma de connexion des branches"});
  for(let i=0;i<n;i++){g.append(svg("line",{x1:x(i),y1:30,x2:x(i),y2:h-20,stroke:"#61708a","stroke-dasharray":"4 4"}),svg("circle",{cx:x(i),cy:24,r:15,fill:"#25334b",stroke:"#b2c7ee"}),svg("text",{x:x(i),y:29,fill:"#e5efff","text-anchor":"middle","font-size":13},i),svg("text",{x:x(i),y:49,fill:"#b2c7ee","text-anchor":"middle","font-size":10},i===0?"Masse":"Nœud "+i))}
  rows.forEach((r,j)=>{if(r.a>=n||r.b>=n||r.a===r.b)return;const y=65+j*32,a=x(r.a),b=x(r.b),mid=(a+b)/2,sign=b>a?1:-1;g.append(svg("path",{d:"M"+a+" "+y+" H"+b,stroke:"#a9b9ff","stroke-width":2,fill:"none"}),svg("path",{d:"M"+b+" "+y+" l"+(-sign*7)+" -4 m"+(sign*7)+" 4 l"+(-sign*7)+" 4",stroke:"#a9b9ff",fill:"none"}),svg("circle",{cx:a,cy:y,r:3,fill:"#a9b9ff"}),svg("rect",{x:mid-27,y:y-10,width:54,height:20,rx:4,fill:"#10182a",stroke:"#8195bf"}),svg("text",{x:mid,y:y+4,fill:"#d4def2","font-size":11,"text-anchor":"middle"},r.kind+(j+1)))});
  root.append(g,el("p","Z : impédance · U : source de tension · I : source de courant. Les flèches indiquent la convention de signe."));
}
function renderCircuit(){
 const n=Number($("nodeCount").value),nodes=Number.isInteger(n)&&n>=2&&n<=8?Array.from({length:n},(_,i)=>[String(i),String(i)]):[];
 $("circuitRows").replaceChildren(...rows.map((r,i)=>{
  const wrap=el("div");wrap.className="studio-row";
  const k=select([["Z","Z (Ω)"],["U","U (V)"],["I","I (A)"]],r.kind,"Type "+(i+1),v=>{r.kind=v;circuitDiagram();update()});
  const a=select(nodes,String(r.a),"Départ "+(i+1),v=>{r.a=Number(v);circuitDiagram();update()}),b=select(nodes,String(r.b),"Arrivée "+(i+1),v=>{r.b=Number(v);circuitDiagram();update()});
  const value=el("input");value.value=r.value;value.maxLength=120;value.setAttribute("aria-label","Valeur de branche "+(i+1));value.oninput=()=>{r.value=value.value;update()};
  wrap.append(k,a,b,value,btn("Supprimer",()=>{rows.splice(i,1);renderCircuit()}));return wrap
 }));circuitDiagram();update();
}
function resetCircuit(){rows=[{kind:"Z",a:1,b:2,value:"100"},{kind:"Z",a:2,b:0,value:"100"},{kind:"U",a:1,b:0,value:"10"}];$("nodeCount").value=3;renderCircuit()}
$("nodeCount").onchange=renderCircuit;$("circuitReset").onclick=resetCircuit;$("circuitAdd").onclick=()=>{if(rows.length>=20){$("studioError").textContent="20 branches maximum.";return}rows.push({kind:"Z",a:1,b:0,value:"100"});renderCircuit()};
for(const v of Object.keys(M.valences)){const o=el("option",v);o.value=v;$("atomType").append(o)}
function renderMolecule(){
 $("atomRows").replaceChildren(...atoms.map((a,i)=>{const item=el("span");item.className="studio-chip";item.append(el("span",(i+1)+" · "+a),btn("×",()=>{atoms.splice(i,1);bonds=bonds.filter(b=>b[0]!==i&&b[1]!==i).map(([a,b,o])=>[a>i?a-1:a,b>i?b-1:b,o]);renderMolecule()}));return item}));
 for(const id of ["bondA","bondB"]){const selected=$(id).value;$(id).replaceChildren(...atoms.map((a,i)=>{const o=el("option",(i+1)+" · "+a);o.value=i;return o}));if(selected!==""&&Number(selected)<atoms.length)$(id).value=selected}
 if(atoms.length>1&&$("bondA").value===$("bondB").value)$("bondB").value=String((Number($("bondA").value)+1)%atoms.length);
 $("bondRows").replaceChildren(...bonds.map(([a,b,o],i)=>{const item=el("span");item.className="studio-chip";item.append(el("span",(a+1)+" "+["","—","=","≡"][o]+" "+(b+1)),btn("×",()=>{bonds.splice(i,1);renderMolecule()}));return item}));
 const root=$("molDiagram");root.replaceChildren();
 try{const r=M.molecule(atoms,bonds);root.append(MoleculeView.draw(r.model),el("p","SMILES : "+r.smiles))}catch(e){root.append(el("p",e.message))}
 update();
}
$("atomAdd").onclick=()=>{if(atoms.length<40){atoms.push($("atomType").value);renderMolecule()}};
$("bondAdd").onclick=()=>{if(atoms.length<2||bonds.length>=48)return;const a=Number($("bondA").value),b=Number($("bondB").value),o=Number($("bondOrder").value);if(a===b||bonds.some(([i,j])=>i===a&&j===b||i===b&&j===a)){$("studioError").textContent="Liaison invalide ou dupliquée.";return}bonds.push([a,b,o]);renderMolecule()};
function resetMol(){atoms=["C","C","O"];bonds=[[0,1,1],[1,2,1]];renderMolecule()}
$("molReset").onclick=resetMol;
for(const b of $("studioTabs").querySelectorAll("button"))b.onclick=()=>{tab=b.dataset.tab;for(const x of $("studioTabs").querySelectorAll("button"))x.setAttribute("aria-pressed",String(x===b));for(const [key,id] of [["math","studioMath"],["circuit","studioCircuit"],["molecule","studioMolecule"]])$(id).hidden=key!==tab;update()};
$("studioCopy").onclick=async()=>{if(command)try{await navigator.clipboard.writeText(command);$("studioError").textContent="Commande copiée."}catch{$("studioError").textContent="Sélectionne la commande pour la copier."}};
mathFields();resetCircuit();resetMol();update();
})();
