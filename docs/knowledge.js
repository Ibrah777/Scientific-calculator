"use strict";
const Knowledge=(()=>{
  const d=typeof KnowledgeData!=="undefined"?KnowledgeData:require("./knowledge-data.js");
  const entries=[];
  function add(id,category,title,keywords,summary,rows,source,command){entries.push({id,category,title,keywords,summary,rows,source,command})}
  for(const [symbol,title,value,unit,status,source] of d.constants)add("constant-"+symbol,"Constantes",title,[symbol],status,[["Symbole",symbol],["Valeur",value],["Unité",unit]],source,'constante("'+symbol+'")');
  for(const [name,mass,diam,density,g,period,distance] of d.planets)add("planet-"+name,"Astronomie",name,["planète","gravité","orbite","système solaire"],"Valeurs arrondies ; diamètre équatorial et gravité de référence.",[["Masse (10²⁴ kg)",mass],["Diamètre (km)",diam],["Masse volumique (kg/m³)",density],["Gravité (m/s²)",g],["Période orbitale (jours)",period],["Distance moyenne au Soleil (10⁶ km)",distance]],"nasa",'planete("'+name+'")');
  d.elements.forEach((symbol,i)=>add("element-"+symbol,"Éléments",d.elementNames[symbol]||symbol,[symbol,String(i+1),"élément"],"Numéro atomique : nombre de protons. Masses abrégées nominales CIAAW 2024 ; consulter la référence pour les incertitudes.",[["Symbole",symbol],["Numéro atomique",i+1],["Masse atomique relative",d.elementWeights[symbol]||"Aucune masse atomique standard publiée"]],"ciaaw",'element("'+symbol+'")'));
  d.formulas.forEach(([category,title,formula,note,command,source],i)=>add("formula-"+i,category,title,["formule",formula],note,[["Relation",formula]],source,command));
  d.molecules.forEach(([title,formula,smiles],i)=>add("molecule-"+i,"Molécules",title,[formula,smiles],"Structure de référence simplifiée.",[["Formule brute",formula],["SMILES",smiles]],"pubchem",'molecule("'+smiles+'")'));
  const norm=s=>String(s).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
  function search(query="",category="Toutes"){
    const q=norm(query),tokens=q.split(/\s+/).filter(Boolean);
    return entries.filter(e=>category==="Toutes"||e.category===category).map(e=>{
      const title=norm(e.title),aliases=e.keywords.map(norm),hay=norm([e.title,e.category,e.summary,...e.keywords,...e.rows.flat()].join(" "));
      if(!tokens.every(t=>hay.includes(t)))return null;
      const score=!q?0:e.keywords.includes(query.trim())?120:title===q?100:aliases.includes(q)?90:title.startsWith(q)?70:title.includes(q)?50:10;
      return {e,score};
    }).filter(Boolean).sort((a,b)=>b.score-a.score).map(v=>v.e);
  }
  return {entries,search,sources:d.sources};
})();
if(typeof module!=="undefined")module.exports=Knowledge;
