"use strict";
(()=>{
  const $=id=>document.getElementById(id);
  const el=(tag,text)=>{const a=document.createElement(tag);if(text!==undefined)a.textContent=String(text);return a};
  let limit=24;
  const categories=["Toutes",...new Set(Knowledge.entries.map(e=>e.category))];
  for(const category of categories){const option=el("option",category);option.value=category;$("knowledgeCategory").append(option)}
  function render(){
    const results=Knowledge.search($("knowledgeSearch").value,$("knowledgeCategory").value);
    $("knowledgeCount").textContent=results.length+" fiche(s) sur "+Knowledge.entries.length;
    $("knowledgeResults").replaceChildren(...results.slice(0,limit).map(e=>{
      const card=el("article");card.className="knowledge-card";
      const small=el("p",e.category);small.className="hint";card.append(small,el("h2",e.title),el("p",e.summary));
      const dl=el("dl");for(const [key,value] of e.rows)dl.append(el("dt",key),el("dd",value));card.append(dl);
      const source=el("a",Knowledge.sources[e.source][0]);source.href=Knowledge.sources[e.source][1];source.target="_blank";source.rel="noopener noreferrer";source.className="knowledge-source";
      const action=el("a","Ouvrir dans la calculatrice");action.className="lab-entry";action.href="index.html?commande="+encodeURIComponent(e.command);
      card.append(source,action);return card;
    }));
    $("knowledgeMore").hidden=results.length<=limit;
  }
  for(const id of ["knowledgeSearch","knowledgeCategory"])$(id).addEventListener(id==="knowledgeSearch"?"input":"change",()=>{limit=24;render()});
  $("knowledgeMore").onclick=()=>{limit+=24;render()};
  render();
})();
