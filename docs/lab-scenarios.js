"use strict";
const LabScenarios=(()=>{
 const key="scientific-lab-scenarios-v1";
 function validate(raw,models,evaluate){
   if(!raw||raw.version!==1||typeof raw.model!=="string"||!Object.hasOwn(models,raw.model)||typeof raw.title!=="string"||!raw.title.trim()||raw.title.length>80||!Array.isArray(raw.values)||raw.values.some(v=>typeof v!=="number"||!Number.isFinite(v)))throw Error("Scénario non valide.");
   evaluate(raw.model,raw.values);
   return {version:1,model:raw.model,title:raw.title.trim(),values:raw.values.slice()};
 }
 function create(model,title,values,models,evaluate){return validate({version:1,model,title,values},models,evaluate)}
 function load(raw,models,evaluate){if(!Array.isArray(raw))return [];const out=[];for(const item of raw.slice(0,20)){try{out.push(validate(item,models,evaluate))}catch{}}return out}
 function parse(text,models,evaluate){if(typeof text!=="string"||text.length>10000)throw Error("Fichier trop volumineux.");return validate(JSON.parse(text),models,evaluate)}
 function overlay(current,reference){
   return {...current,series:[...current.series.map(s=>({...s,reference:false})),...reference.series.map(s=>({...s,name:"Réf. · "+s.name,reference:true}))],markers:current.markers||[]};
 }
 function csv(result){
   const rows=["serie;x;y",...result.series.flatMap(s=>s.points.map(([x,y])=>s.name+";"+x+";"+(y??"")))];
   return rows.join("\n");
 }
 return {key,validate,create,load,parse,overlay,csv};
})();
if(typeof module!=="undefined")module.exports=LabScenarios;
