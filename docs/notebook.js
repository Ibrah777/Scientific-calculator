"use strict";
(()=>{
const M=NotebookModel,$=id=>document.getElementById(id),el=(tag,text)=>{const a=document.createElement(tag);if(text!==undefined)a.textContent=String(text);return a};
const storageKey="scientific-notebooks-v1";
let projects=[],active=null,results=Object.create(null),worker=null,running=false,sequence=0,queue=[],timer=null,dirty=false;
try{const raw=JSON.parse(localStorage.getItem(storageKey)||"[]");if(Array.isArray(raw))for(const item of raw.slice(0,20)){try{const p=M.validate(item);if(!projects.some(x=>x.id===p.id))projects.push(p)}catch{}}}catch{}
if(!projects.length)projects.push(M.project());
active=projects[0];
function status(message){$("nbStatus").textContent=message}
function persist(){try{localStorage.setItem(storageKey,JSON.stringify(projects));dirty=false;return true}catch{dirty=true;status("Stockage indisponible : exporte le JSON");return false}}
function changed(invalidate=true){active.updated=new Date().toISOString();if(invalidate){results=Object.create(null);for(const node of document.querySelectorAll(".nb-output"))node.replaceChildren()}persist()}
function button(label,fn,disabled=false){const b=el("button",label);b.type="button";b.className="secondary";b.disabled=disabled;b.onclick=fn;return b}
function stop(message="Exécution arrêtée"){clearTimeout(timer);worker?.terminate();worker=null;running=false;queue=[];status(message);render()}
function setBusy(){for(const id of ["nbRun","nbNew","nbTemplate","nbDelete","nbAddText","nbAddCalc","nbImport","nbTitle","nbSubject"])$(id).disabled=running;$("nbCancel").disabled=!running}
function plot(r){
 const curves=(r.curves|| (r.points?[{label:"Courbe",points:r.points}]:[])).filter(c=>Array.isArray(c.points));if(!curves.length)return null;
 const all=curves.flatMap(c=>c.points).filter(p=>Array.isArray(p)&&Number.isFinite(p[0])&&Number.isFinite(p[1]));if(!all.length)return null;
 let xmin=Math.min(...all.map(p=>p[0])),xmax=Math.max(...all.map(p=>p[0])),ymin=Math.min(...all.map(p=>p[1])),ymax=Math.max(...all.map(p=>p[1]));
 if(xmin===xmax){xmin-=1;xmax+=1}if(ymin===ymax){ymin-=1;ymax+=1}
 const ns="http://www.w3.org/2000/svg",s=(tag,attrs)=>{const a=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))a.setAttribute(k,String(v));return a};
 const svg=s("svg",{viewBox:"0 0 640 280",class:"nb-plot",role:"img","aria-label":"Graphique du résultat"});
 const X=x=>50+(x-xmin)/(xmax-xmin)*570,Y=y=>240-(y-ymin)/(ymax-ymin)*220;
 const colors=["#9caaff","#72d9bd","#f7ae74","#f49cb3","#cdb3ff"];
 for(let i=0;i<=4;i++){const x=xmin+(xmax-xmin)*i/4,y=ymin+(ymax-ymin)*i/4;svg.append(s("path",{d:"M"+X(x)+" 20 V240 M50 "+Y(y)+" H620",stroke:"#d4def2","stroke-opacity":.13}));const tx=s("text",{x:X(x),y:256,"text-anchor":"middle"});tx.textContent=Number(x.toPrecision(4));const ty=s("text",{x:45,y:Y(y)+4,"text-anchor":"end"});ty.textContent=Number(y.toPrecision(4));svg.append(tx,ty)}
 curves.forEach((c,i)=>{let d="",open=false;for(const p of c.points){if(!Array.isArray(p)||!Number.isFinite(p[0])||!Number.isFinite(p[1])){open=false;continue}d+=(open?" L":" M")+X(p[0])+" "+Y(p[1]);open=true}svg.append(s("path",{d,stroke:colors[i%colors.length]}))});
 const wrap=el("div");wrap.append(svg,el("p",curves.map((c,i)=>(i+1)+". "+c.label).join(" · ")));return wrap;
}
function output(node,r){
 node.replaceChildren();if(!r)return;
 if(r.error){const p=el("p",r.error);p.className="nb-error";node.append(p);return}
 node.append(el("pre",(r.pretty??r.text)+(r.unit?" "+r.unit:"")));
 if(r.latex){const d=el("details");d.append(el("summary","LaTeX"),el("pre",r.latex));node.append(d)}
 for(const data of [r.table,r.punnett])if(data?.headers&&data?.rows){const wrap=el("div");wrap.className="result-table";const table=el("table"),head=el("tr");for(const v of data.headers){const th=el("th",v);th.scope="col";head.append(th)}const h=el("thead");h.append(head);table.append(h);const b=el("tbody");for(const row of data.rows){const tr=el("tr");for(const v of row)tr.append(el("td",v));b.append(tr)}table.append(b);wrap.append(table);node.append(wrap)}
 if(r.alignment)node.append(el("pre",r.alignment.join("\n")));
 if(r.molecule){try{node.append(MoleculeView.draw(r.molecule))}catch{}}
 const chart=plot(r);if(chart)node.append(chart);if(r.surface)node.append(el("p","Surface 3D : utiliser la calculatrice pour la visualiser."));
 if(r.steps?.length){const d=el("details"),list=el("ol");d.append(el("summary","Méthode et étapes"));for(const step of r.steps)list.append(el("li",step));d.append(list);node.append(d)}
}
function library(){const filter=$("nbFilter").value;$("nbProjects").replaceChildren(...projects.filter(p=>filter==="Toutes"||p.subject===filter).map(p=>{const b=button(p.title,()=>{active=p;results=Object.create(null);render()},running);b.classList.add("nb-project");b.setAttribute("aria-current",String(p===active));return b}))}
function render(){
 $("nbTitle").value=active.title;$("nbSubject").value=active.subject;library();setBusy();
 $("nbCells").replaceChildren(...active.cells.map((c,i)=>{
  const area=el("article");area.className="nb-cell";area.dataset.type=c.type;
  const tools=el("div");tools.className="nb-cell-tools";tools.append(el("strong",(i+1)+" · "+(c.type==="calc"?"Calcul":"Texte")));
  if(c.type==="calc")tools.append(button("Exécuter jusqu’ici",()=>run(c.id),running));
  tools.append(button("↑",()=>{M.move(active,c.id,-1);changed();render()},running||i===0),button("↓",()=>{M.move(active,c.id,1);changed();render()},running||i===active.cells.length-1),button("Supprimer",()=>{if(c.source.trim()&&!confirm("Supprimer cette cellule ?"))return;active.cells=active.cells.filter(x=>x.id!==c.id);changed();render()},running));
  const input=el("textarea");input.value=c.source;input.maxLength=c.type==="calc"?500:10000;input.disabled=running;input.setAttribute("aria-label","Cellule "+(i+1)+" "+c.type);input.placeholder=c.type==="calc"?"a := 1/3 ou derivative(x^2,x)":"Notes, hypothèses, équations…";input.oninput=()=>{c.source=input.value;changed()};area.append(tools,input);
  if(c.type==="calc"){const out=el("div");out.className="nb-output";out.setAttribute("aria-live","polite");output(out,results[c.id]);area.append(out)}
  return area;
 }));
}
function next(){
 if(!running)return;
 if(!queue.length){stop("Exécution terminée");return}
 const c=queue.shift(),id=++sequence;status("Calcul : "+c.source.slice(0,65));
 timer=setTimeout(()=>{results[c.id]={error:"Calcul interrompu après 45 secondes."};stop("Calcul interrompu")},45000);
 worker.postMessage({id,expression:c.source,notebook:true});
 worker.onmessage=({data})=>{if(!running||data.type!=="result"||data.id!==id)return;clearTimeout(timer);results[c.id]=data.result;render();if(data.result.error){stop("Arrêt à la première erreur");return}next()};
}
function run(through=null){
 if(running)return;queue=M.execution(active,through);results=Object.create(null);
 if(!queue.length){status("Aucune cellule de calcul renseignée");render();return}
 running=true;render();status("Chargement de SymPy…");
 try{worker=new Worker("worker.js")}catch(error){stop(error.message);return}
 timer=setTimeout(()=>stop("Chargement trop long : vérifie la connexion"),120000);
 worker.onerror=e=>stop(e.message||"Erreur du moteur");
 worker.onmessage=({data})=>{if(data.type==="ready"){clearTimeout(timer);next()}else if(data.type==="fatal")stop(data.error)};
}
function addProject(p){if(running)return false;if(projects.length>=20){status("20 notebooks maximum : exporte puis supprime un projet");return false}projects.push(p);active=p;results=Object.create(null);$("nbFilter").value="Toutes";persist();render();return true}
function download(text,name,type){const url=URL.createObjectURL(new Blob([text],{type})),a=el("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
function filename(){return active.title.replace(/[^a-zA-Z0-9À-ÿ_-]+/g,"-").slice(0,80)||"notebook"}
for(const v of ["Toutes",...M.subjects]){const o=el("option",v);o.value=v;$("nbFilter").append(o)}
for(const v of M.subjects){const o=el("option",v);o.value=v;$("nbSubject").append(o)}
$("nbFilter").onchange=library;
$("nbTitle").oninput=()=>{active.title=$("nbTitle").value.trim()||"Sans titre";changed(false);library()};
$("nbSubject").onchange=()=>{active.subject=$("nbSubject").value;changed(false);library()};
$("nbNew").onclick=()=>addProject(M.project());
$("nbTemplate").onclick=()=>{const p=M.project("Énergie électrique","Physique");p.cells=[M.cell("text","Résistance seule : calculer le courant, la puissance puis l’énergie. Hypothèse : courant continu, résistance idéale."),M.cell("calc","U := 12"),M.cell("calc","R := 6"),M.cell("calc","courant := U/R"),M.cell("calc","puissance := U*courant"),M.cell("calc","puissance*120"),M.cell("calc","plot(puissance*x,x,0,120)")];addProject(p)};
$("nbDelete").onclick=()=>{if(!confirm("Supprimer ce notebook local ?"))return;projects=projects.filter(p=>p!==active);if(!projects.length)projects.push(M.project());active=projects[0];results=Object.create(null);persist();render()};
for(const [id,type] of [["nbAddText","text"],["nbAddCalc","calc"]])$(id).onclick=()=>{if(active.cells.length>=60){status("60 cellules maximum");return}active.cells.push(M.cell(type));changed();render()};
$("nbRun").onclick=()=>run();$("nbCancel").onclick=()=>stop();$("nbSave").onclick=()=>{if(persist())status("Notebook enregistré localement")};
$("nbExport").onclick=()=>download(JSON.stringify(active,null,2),filename()+".json","application/json");
$("nbPrint").onclick=()=>{const root=$("nbPrintArea");root.replaceChildren(el("h1",active.title),el("p",active.subject));active.cells.forEach((c,i)=>{const section=el("section");section.className="print-cell";section.append(el("h2",(i+1)+" · "+(c.type==="calc"?"Calcul":"Note")),el("pre",c.source));if(c.type==="calc"){const out=el("div");output(out,results[c.id]);if(!results[c.id])out.append(el("p","Non exécuté"));section.append(out);for(const d of section.querySelectorAll("details"))d.open=true}root.append(section)});window.print()};
$("nbReport").onclick=()=>download(M.report(active,results),filename()+".txt","text/plain;charset=utf-8");
$("nbImport").onchange=async()=>{const file=$("nbImport").files[0];if(!file)return;try{if(file.size>700000)throw Error("Fichier trop volumineux");const p=M.importText(await file.text());if(running)throw Error("Arrête le calcul avant l’import.");addProject(p)}catch(e){status("Import : "+e.message)}finally{$("nbImport").value=""}};
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=""}});
render();
})();
