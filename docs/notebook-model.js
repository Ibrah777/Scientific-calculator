"use strict";
const NotebookModel=(()=>{
  const subjects=["Mathématiques","Physique","Chimie","SVT","Autre"];
  const uid=()=>Date.now().toString(36)+"-"+Math.random().toString(36).slice(2,12);
  function cell(type="calc",source=""){return {id:uid(),type,source}}
  function project(title="Nouveau notebook",subject="Mathématiques"){return {version:1,id:uid(),title,subject,cells:[cell("text","Notes et objectifs"),cell("calc","")],updated:new Date().toISOString()}}
  function validate(raw){
    if(!raw||raw.version!==1||typeof raw.title!=="string"||!raw.title.trim()||raw.title.length>120||!subjects.includes(raw.subject)||!Array.isArray(raw.cells)||raw.cells.length>60)throw Error("Notebook incompatible (format v1, 60 cellules maximum).");
    const seen=new Set();
    const cells=raw.cells.map(c=>{
      if(!c||!["text","calc"].includes(c.type)||typeof c.source!=="string"||c.source.length>(c.type==="calc"?500:10000))throw Error("Cellule non valide.");
      const id=typeof c.id==="string"&&/^[a-zA-Z0-9-]{1,80}$/.test(c.id)&&!seen.has(c.id)?c.id:uid();seen.add(id);
      return {id,type:c.type,source:c.source};
    });
    return {version:1,id:typeof raw.id==="string"&&/^[a-zA-Z0-9-]{1,80}$/.test(raw.id)?raw.id:uid(),title:raw.title.trim(),subject:raw.subject,cells,updated:typeof raw.updated==="string"&&Number.isFinite(Date.parse(raw.updated))?raw.updated:new Date().toISOString()};
  }
  function importText(text){if(typeof text!=="string"||text.length>700000)throw Error("Fichier trop volumineux.");const p=validate(JSON.parse(text));p.id=uid();return p}
  function move(p,id,delta){const i=p.cells.findIndex(c=>c.id===id),j=i+delta;if(i<0||j<0||j>=p.cells.length)return false;[p.cells[i],p.cells[j]]=[p.cells[j],p.cells[i]];return true}
  function execution(p,through=null){const i=through===null?p.cells.length-1:p.cells.findIndex(c=>c.id===through);if(through!==null&&i<0)throw Error("Cellule introuvable.");return p.cells.slice(0,i+1).filter(c=>c.type==="calc"&&c.source.trim())}
  function report(p,results){return [p.title,p.subject,...p.cells.flatMap(c=>{const r=results[c.id];return c.type==="text"?[c.source]:["Calcul : "+c.source,r?.error?"Erreur : "+r.error:r?"Résultat : "+r.text+(r.unit?" "+r.unit:""):"Non exécuté",...(r?.steps||[]),...(r?.table?[r.table.headers.join("\t"),...r.table.rows.map(row=>row.join("\t"))]:[])]})].join("\n\n")}
  return {subjects,uid,cell,project,validate,importText,move,execution,report};
})();
if(typeof module!=="undefined")module.exports=NotebookModel;
