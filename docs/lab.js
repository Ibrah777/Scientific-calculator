"use strict";
(()=>{
  const $=id=>document.getElementById(id),{models,evaluate}=LabModels;
  const canvas=$("labCanvas"),ctx=canvas.getContext("2d"),W=canvas.width,H=canvas.height;
  const colors=["#a9b9ff","#f7a963","#7edbc3","#ed9dce"],margin={l:78,r:28,t:22,b:70};
  let key="pendule",subject="Physique",values=[],data=null,frame=0,cursor=null,transform=null,reference=null,currentData=null,referenceData=null,saved=[];
  const S=LabScenarios;
  try{saved=S.load(JSON.parse(localStorage.getItem(S.key)||"[]"),models,evaluate)}catch{}
  const make=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el};
  const fmt=v=>typeof v==="number"?Number(v.toPrecision(5)).toLocaleString("fr-FR",{maximumSignificantDigits:5}):String(v);
  function stop(){cancelAnimationFrame(frame);frame=0;$("labPlay").textContent="Animer le tracé"}
  function nav(){
    $("labSubjects").replaceChildren(...[...new Set(Object.values(models).map(m=>m.subject))].map(s=>{const b=make("button",s);b.setAttribute("aria-pressed",String(s===subject));b.onclick=()=>choose(Object.keys(models).find(k=>models[k].subject===s));return b}));
    const q=$("labSearch").value.trim().normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
    const norm=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
    $("labExperiments").replaceChildren(...Object.entries(models).filter(([k,m])=>q?norm(m.title+" "+m.subject).includes(q):m.subject===subject).map(([k,m])=>{const b=make("button",m.title);b.setAttribute("aria-pressed",String(k===key));b.onclick=()=>choose(k);return b}));
  }
  function choose(k,initial=null){
    stop();if(reference&&reference.model!==k)reference=null;key=k;const m=models[k];subject=m.subject;values=initial?initial.slice():m.params.map(p=>p.value);cursor=null;nav();
    $("labTitle").textContent=m.title;$("labFormula").textContent=m.formula;$("labNote").textContent=m.note;
    $("labParams").replaceChildren(...m.params.map((p,i)=>{
      const wrap=make("div","");wrap.className="lab-param";const label=make("label",p.name),out=make("output",fmt(values[i])+" "+p.unit),input=document.createElement("input");
      input.type="range";input.id="lab-param-"+i;label.htmlFor=input.id;out.htmlFor=input.id;label.append(out);
      input.min=p.min;input.max=p.max;input.step=p.step;input.value=values[i];
      input.oninput=()=>{stop();cursor=null;values[i]=Number(input.value);out.textContent=fmt(values[i])+" "+p.unit;update()};
      wrap.append(label,input);return wrap;
    }));update();
  }
  function update(){
    try{currentData=evaluate(key,values);referenceData=reference?evaluate(key,reference.values):null;data=referenceData?S.overlay(currentData,referenceData):currentData;$("labError").hidden=true}
    catch(e){data=null;currentData=null;$("labError").hidden=false;$("labError").textContent=e.message}
    $("labCompare").textContent=reference?"Comparaison : "+reference.title+" (courbes pointillées)"+(data?.parametric?" · trajectoires cartésiennes":""):"";
    $("labClearReference").disabled=!reference;
    $("labMetrics").replaceChildren(...(currentData?.metrics||[]).map(m=>{const box=make("div","");box.className="lab-metric";box.append(make("span",m.name),make("strong",fmt(m.value)+(m.unit?" "+m.unit:"")));if(reference){const old=referenceData?.metrics.find(a=>a.name===m.name);if(old)box.append(make("span","Réf. : "+fmt(old.value)+(old.unit?" "+old.unit:"")))}return box}));
    $("labLegend").replaceChildren(...(data?.series||[]).map((s,i)=>{const el=make("span",(s.reference?"┄ ":"● ")+s.name);el.style.color=colors[(s.reference?i-currentData.series.length:i)%colors.length];return el}));
    $("labPlay").disabled=!!data?.parametric;
    draw();
  }
  function draw(){
    ctx.fillStyle="#10182a";ctx.fillRect(0,0,W,H);transform=null;if(!data){$("labReadout").textContent="";return}
    const m=models[key],all=data.series.flatMap(s=>s.points).concat(data.markers||[]),valid=all.filter(p=>Number.isFinite(p[1]));
    if(!valid.length)return;
    let xmin=Math.min(...all.map(p=>p[0])),xmax=Math.max(...all.map(p=>p[0]));if(xmin===xmax){xmin-=1;xmax+=1}
    let ymin=Math.min(...valid.map(p=>p[1])),ymax=Math.max(...valid.map(p=>p[1]));if(ymin===ymax){ymin-=1;ymax+=1}
    const pad=(ymax-ymin)*.06;ymin-=pad;ymax+=pad;
    const right=W-margin.r,bottom=H-margin.b,dx=right-margin.l,dy=bottom-margin.t;
    if(data.equalAxes){const scale=Math.max((xmax-xmin)/dx,(ymax-ymin)/dy),cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;xmin=cx-scale*dx/2;xmax=cx+scale*dx/2;ymin=cy-scale*dy/2;ymax=cy+scale*dy/2}
    const X=x=>margin.l+(x-xmin)/(xmax-xmin||1)*dx,Y=y=>bottom-(y-ymin)/(ymax-ymin)*dy;
    transform={xmin,xmax,X,Y,dx};ctx.font="15px system-ui";ctx.fillStyle="#a9b5cf";ctx.strokeStyle="#394661";ctx.lineWidth=1;
    for(let i=0;i<=5;i++){const x=xmin+(xmax-xmin)*i/5,y=ymin+(ymax-ymin)*i/5;ctx.beginPath();ctx.moveTo(X(x),margin.t);ctx.lineTo(X(x),bottom);ctx.moveTo(margin.l,Y(y));ctx.lineTo(right,Y(y));ctx.stroke();ctx.textAlign="center";ctx.fillText(fmt(x),X(x),bottom+23);ctx.textAlign="right";ctx.fillText(fmt(y),margin.l-7,Y(y)+5)}
    ctx.textAlign="center";ctx.fillText(m.x,(margin.l+right)/2,H-12);ctx.save();ctx.translate(15,(margin.t+bottom)/2);ctx.rotate(-Math.PI/2);ctx.fillText(m.y,0,0);ctx.restore();
    ctx.save();ctx.beginPath();ctx.rect(margin.l,margin.t,dx,dy);ctx.clip();
    data.series.forEach((s,i)=>{ctx.strokeStyle=colors[(s.reference?i-currentData.series.length:i)%colors.length];ctx.setLineDash(s.reference?[8,6]:[]);ctx.lineWidth=s.reference?1.8:2.5;ctx.beginPath();let active=false;for(const [x,y] of s.points){if(!Number.isFinite(y)){active=false;continue}if(active)ctx.lineTo(X(x),Y(y));else ctx.moveTo(X(x),Y(y));active=true}ctx.stroke()});ctx.setLineDash([]);
    ctx.fillStyle="#fff";for(const [x,y] of data.markers||[]){ctx.beginPath();ctx.arc(X(x),Y(y),5,0,Math.PI*2);ctx.fill()}
    const readings=[];
    if(cursor!==null&&!data.parametric){ctx.strokeStyle="#ffffff99";ctx.beginPath();ctx.moveTo(X(cursor),margin.t);ctx.lineTo(X(cursor),bottom);ctx.stroke();for(const [i,s] of data.series.entries()){const point=s.points.reduce((a,b)=>Math.abs(a[0]-cursor)<=Math.abs(b[0]-cursor)?a:b);if(!Number.isFinite(point[1]))continue;ctx.fillStyle=colors[(s.reference?i-currentData.series.length:i)%colors.length];ctx.beginPath();ctx.arc(X(point[0]),Y(point[1]),5,0,Math.PI*2);ctx.fill();readings.push(s.name+" : "+fmt(point[1]))}}
    ctx.restore();$("labReadout").textContent=data.parametric?"Trajectoire cartésienne ; axes à échelle identique.":cursor===null?"Sélectionne un point du graphique pour lire les valeurs.":"x ≈ "+fmt(cursor)+" · "+readings.join(" · ");
  }
  canvas.addEventListener("pointerdown",e=>{if(!transform||data?.parametric)return;stop();const rect=canvas.getBoundingClientRect(),x=(e.clientX-rect.left)*W/rect.width;const f=Math.max(0,Math.min(1,(x-margin.l)/transform.dx));cursor=transform.xmin+f*(transform.xmax-transform.xmin);draw()});
  $("labReset").onclick=()=>choose(key);
  $("labPlay").onclick=()=>{if(!data||!transform||data.parametric)return;if(frame){stop();return}let start;const {xmin,xmax}=transform;$("labPlay").textContent="Pause";function tick(t){if(start===undefined)start=t;const p=Math.min(1,(t-start)/6000);cursor=xmin+p*(xmax-xmin);draw();if(p<1)frame=requestAnimationFrame(tick);else stop()}frame=requestAnimationFrame(tick)};
  function download(blob,name){const url=URL.createObjectURL(blob),a=make("a","");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
  $("labPNG").onclick=()=>{if(data)canvas.toBlob(b=>{if(b)download(b,key+".png")},"image/png")};
  $("labCSV").onclick=()=>{if(!data)return;download(new Blob([S.csv(data)],{type:"text/csv;charset=utf-8"}),key+".csv")};
  function scenarioStatus(s){$("labScenarioStatus").textContent=s}
  function renderSaved(){const previous=$("labSaved").value;$("labSaved").replaceChildren(...saved.map((s,i)=>{const o=make("option",s.title+" · "+models[s.model].title);o.value=String(i);return o}));if(previous!==""&&saved[Number(previous)])$("labSaved").value=previous;for(const id of ["labLoad","labDelete","labExport"])$(id).disabled=!saved.length}
  function persist(){try{localStorage.setItem(S.key,JSON.stringify(saved));return true}catch{scenarioStatus("Stockage indisponible : exporte le scénario.");return false}}
  function snapshot(){return S.create(key,$("labScenarioName").value.trim()||models[key].title,values,models,evaluate)}
  function selected(){return $("labSaved").value===""?null:saved[Number($("labSaved").value)]}
  $("labSearch").oninput=nav;
  $("labSave").onclick=()=>{try{if(saved.length>=20)throw Error("20 scénarios maximum.");saved.push(snapshot());renderSaved();$("labSaved").value=String(saved.length-1);if(persist())scenarioStatus("Scénario sauvegardé.")}catch(e){scenarioStatus(e.message)}};
  $("labReference").onclick=()=>{try{reference=snapshot();stop();cursor=null;update();scenarioStatus("Référence mémorisée : modifie les paramètres pour comparer.")}catch(e){scenarioStatus(e.message)}};
  $("labClearReference").onclick=()=>{reference=null;stop();update();scenarioStatus("Référence retirée.")};
  $("labLoad").onclick=()=>{const s=selected();if(s){$("labScenarioName").value=s.title;choose(s.model,s.values);scenarioStatus("Scénario chargé.")}};
  $("labDelete").onclick=()=>{if(!selected()||!confirm("Supprimer ce scénario ?"))return;saved.splice(Number($("labSaved").value),1);renderSaved();if(persist())scenarioStatus("Scénario supprimé.")};
  $("labExport").onclick=()=>{const s=selected();if(s)download(new Blob([JSON.stringify(s,null,2)],{type:"application/json"}),"scenario-"+s.model+".json")};
  $("labImport").onchange=async()=>{const file=$("labImport").files[0];if(!file)return;try{if(file.size>10000||saved.length>=20)throw Error("Fichier trop volumineux ou bibliothèque pleine.");const s=S.parse(await file.text(),models,evaluate);if(saved.length>=20)throw Error("Bibliothèque pleine.");saved.push(s);renderSaved();$("labSaved").value=String(saved.length-1);if(persist())scenarioStatus("Scénario importé. Clique sur Charger.")}catch(e){scenarioStatus(e.message)}finally{$("labImport").value=""}};
  canvas.addEventListener("keydown",e=>{if(!transform||data?.parametric||!["ArrowLeft","ArrowRight","Home"].includes(e.key))return;e.preventDefault();stop();const {xmin,xmax}=transform;cursor=e.key==="Home"?xmin:Math.max(xmin,Math.min(xmax,(cursor??xmin)+(e.key==="ArrowLeft"?-1:1)*(xmax-xmin)/100));draw()});
  renderSaved();choose(key);

})();
