"use strict";
const StudioModel=(()=>{
  // Inputs are sent to the existing restricted Python parser, never evaluated in JS.
  const text=(v,name)=>{v=String(v??"").trim();if(!v||v.length>150||/[;"'{}\\\r\n]/.test(v))throw Error(name+" : expression invalide.");return v};
  const scalar=(v,name)=>{v=text(v,name);if(!/^[0-9eE.+\-*/() Ipi]+$/.test(v))throw Error(name+" : nombre ou expression numérique attendue.");return v};
  const symbol=v=>{if(!/^[A-Za-z][A-Za-z0-9]{0,20}$/.test(v)||["c","e","I","pi","h","NA","inf"].includes(v))throw Error("Variable non réservée attendue.");return v};
  const templates={
    derivative:{label:"Dérivée",fields:[["f","Fonction","x^2*sin(x)"],["x","Variable","x"],["n","Ordre","1"]],build:v=>"derivative("+text(v.f,"Fonction")+","+symbol(v.x)+","+scalar(v.n,"Ordre")+")"},
    integral:{label:"Intégrale définie",fields:[["f","Intégrande","x^2"],["x","Variable","x"],["a","Borne basse","0"],["b","Borne haute","3"]],build:v=>"integrate("+text(v.f,"Intégrande")+","+symbol(v.x)+","+scalar(v.a,"Borne")+","+scalar(v.b,"Borne")+")"},
    equation:{label:"Équation réelle",fields:[["lhs","Membre gauche","x^2-5*x+6"],["rhs","Membre droit","0"],["x","Inconnue","x"]],build:v=>"resoudre_reel("+text(v.lhs,"Gauche")+","+text(v.rhs,"Droite")+","+symbol(v.x)+")"},
    limit:{label:"Limite",fields:[["f","Fonction","sin(x)/x"],["x","Variable","x"],["a","Point","0"]],build:v=>"limit("+text(v.f,"Fonction")+","+symbol(v.x)+","+scalar(v.a,"Point")+")"},
    plot:{label:"Courbe",fields:[["f","Fonction","sin(x)"],["x","Variable","x"],["a","Borne basse","-6"],["b","Borne haute","6"]],build:v=>"plot("+text(v.f,"Fonction")+","+symbol(v.x)+","+scalar(v.a,"Borne")+","+scalar(v.b,"Borne")+")"},
    matrix:{label:"Déterminant 2 × 2",fields:[["a","a₁₁","1"],["b","a₁₂","2"],["c","a₂₁","3"],["d","a₂₂","4"]],build:v=>"det(matrix([["+scalar(v.a,"a11")+","+scalar(v.b,"a12")+"],["+scalar(v.c,"a21")+","+scalar(v.d,"a22")+"]]))"}
  };
  function math(key,values){const t=templates[key];if(!t)throw Error("Modèle inconnu.");const cmd=t.build(values);if(cmd.length>500)throw Error("Commande trop longue.");return cmd}
  function circuit(n,rows){
    if(!Number.isInteger(n)||n<2||n>8||!Array.isArray(rows)||rows.length>20)throw Error("Circuit : 2 à 8 nœuds, 20 branches maximum.");
    const groups={Z:[],U:[],I:[]};
    for(const row of rows){const a=Number(row.a),b=Number(row.b);if(!Object.hasOwn(groups,row.kind)||!Number.isInteger(a)||!Number.isInteger(b)||a<0||b<0||a>=n||b>=n||a===b)throw Error("Nœuds distincts et valides requis.");
      const v=scalar(row.value,"Valeur");groups[row.kind].push("["+a+","+b+","+v+"]")}
    if(groups.U.length>5)throw Error("5 sources de tension maximum.");
    const cmd="circuit_noeuds("+n+","+["Z","U","I"].map(k=>"["+groups[k].join(",")+"]").join(",")+")";
    if(cmd.length>500)throw Error("Commande trop longue.");return cmd;
  }
  const valences={C:4,N:3,O:2,F:1,Cl:1,Br:1,I:1};
  function molecule(atoms,bonds){
    if(!Array.isArray(atoms)||atoms.length<1||atoms.length>40||atoms.some(e=>!Object.hasOwn(valences,e)))throw Error("1 à 40 atomes compatibles.");
    if(!Array.isArray(bonds)||bonds.length>48)throw Error("Trop de liaisons.");
    const adj=atoms.map(()=>[]),seen=new Set(),h=atoms.map(e=>valences[e]);
    for(const bond of bonds){
      if(!Array.isArray(bond)||bond.length!==3)throw Error("Liaison invalide.");
      const [a,b,o]=bond,k=Math.min(a,b)+":"+Math.max(a,b);
      if(!Number.isInteger(a)||!Number.isInteger(b)||a<0||b<0||a>=atoms.length||b>=atoms.length||a===b||![1,2,3].includes(o)||seen.has(k))throw Error("Liaison invalide ou dupliquée.");
      seen.add(k);adj[a].push([b,o]);adj[b].push([a,o]);h[a]-=o;h[b]-=o;
    }
    if(h.some(v=>v<0))throw Error("Valence dépassée.");
    const visited=new Set(),tree=atoms.map(()=>[]),treeEdges=new Set(),rings=atoms.map(()=>[]);
    function dfs(a){visited.add(a);for(const [b,o] of adj[a])if(!visited.has(b)){tree[a].push([b,o]);treeEdges.add(Math.min(a,b)+":"+Math.max(a,b));dfs(b)}}
    dfs(0);if(visited.size!==atoms.length)throw Error("La molécule doit être connexe.");
    let ring=0;const bondChar=o=>o===1?"":o===2?"=":"#";
    for(const [a,b,o] of bonds){if(treeEdges.has(Math.min(a,b)+":"+Math.max(a,b)))continue;if(++ring>9)throw Error("9 fermetures de cycle maximum.");rings[a].push(bondChar(o)+ring);rings[b].push(String(ring))}
    function encode(i){const kids=tree[i];return atoms[i]+rings[i].join("")+kids.map(([j,o],k)=>{const part=bondChar(o)+encode(j);return k<kids.length-1?"("+part+")":part}).join("")}
    const smiles=encode(0);if(smiles.length>180)throw Error("SMILES trop long.");
    return {smiles,model:{atoms:atoms.map((element,i)=>({element,hydrogens:h[i]})),bonds:bonds.map(b=>b.slice())},command:'molecule("'+smiles+'")'};
  }
  return {templates,math,circuit,molecule,valences};
})();
if(typeof module!=="undefined")module.exports=StudioModel;
