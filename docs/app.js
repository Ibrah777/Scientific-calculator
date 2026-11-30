"use strict";
const $=id=>document.getElementById(id);
const subjects={
  maths:{name:"Mathématiques",description:"Calcul exact, algèbre, analyse, probabilités et matrices.",examples:["1/3+1/6","factor(x^2-5*x+6)","solve(x^2-5*x+6,x)","derivative(sin(x)*x,x)","integrate(x^2,x,0,3)","limit(sin(x)/x,x,0)","sum(k,k,1,100)","trinome(1,-5,6)","eqdiff(2,3,1)","binomiale(10,1/2,4)","det(matrix([[1,2],[3,4]]))","plot(sin(x),x,-6,6)"]},
  physique:{name:"Physique",description:"Mécanique, électricité, ondes et incertitudes. Valeurs en unités SI.",examples:["ohm(220,0.02)","cinetique(1200,20)","onde(440,343)","gravitation(5.972e24,7.348e22,384400000)","incertitude(0.03,0.04)","h*500e12","c/500e-9"]},
  chimie:{name:"Chimie",description:"Concentrations, pH idéal, masses molaires et réactions neutres.",examples:['masse("H2SO4")','masse("Ca(OH)2")','equilibre("C3H8+O2=CO2+H2O")',"dilution(0.2,10,100)","ph(1e-3)"]},
  svt:{name:"SVT",description:"Génétique des populations, croissance et microbiologie.",examples:["hardy(0.7)","croissance(100,0.2,5)","generation(100,8)","dilution_serie(1,1/10,3)","binomiale(4,1/4,2)"]}
};
subjects.maths.examples.push("suite_arith(2,3,4)","suite_geo(2,3,4)","stats([1,2,3])","taylor(exp(x),x,0,4)");
subjects.physique.examples.push("gaz(1,300,1)","projectile(10,45)","radioactif(80,6,2)");
subjects.chimie.examples.push("n_masse(18,18)","avancement([-2,-1,2],[4,1,0])");
subjects.svt.examples.push('adn("ACGTGCTA")',"logistique(10,100,1,4)","radioactif(80,6,2)");
let worker,busy=false,ready=false,serial=0,pending=null;
let history=[];try{const saved=JSON.parse(localStorage.getItem("scientifique-history")||"[]");if(Array.isArray(saved))history=saved.filter(e=>typeof e.expression==="string"&&typeof e.text==="string").slice(0,40)}catch{}
const make=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el};
function showSubject(key){
  const subject=subjects[key];
  $("subjectTitle").textContent=subject.name;$("description").textContent=subject.description;
  for(const button of $("subjects").children)button.setAttribute("aria-pressed",String(button.dataset.key===key));
  $("examples").replaceChildren(...subject.examples.map(example=>{const b=make("button",example);b.type="button";b.onclick=()=>{$("expression").value=example;$("expression").focus()};return b}));
}
for(const [key,subject] of Object.entries(subjects)){const b=make("button",subject.name);b.dataset.key=key;b.onclick=()=>showSubject(key);$("subjects").append(b)}
for(const token of ["7","8","9","/","4","5","6","*","1","2","3","-","0",".","^","+","(",")","x",",","pi","sqrt(","sin(","cos("]){
  const b=make("button",token);b.type="button";b.onclick=()=>{const el=$("expression");el.setRangeText(token,el.selectionStart,el.selectionEnd,"end");el.focus()};$("keys").append(b)
}
function updateButtons(){$("submit").disabled=!ready||busy;$("cancel").disabled=!busy}
function start(){
  ready=false;busy=false;updateButtons();$("status").textContent="Chargement de SymPy…";
  const current=new Worker("worker.js");worker=current;
  current.onmessage=({data})=>{
    if(current!==worker)return;
    if(data.type==="ready"){ready=true;$("status").textContent=data.count+" vérifications réussies";updateButtons()}
    if(data.type==="fatal"){ready=false;busy=false;$("status").textContent="Moteur indisponible";showError(data.error);updateButtons()}
    if(data.type==="result"&&data.id===pending?.id){const expression=pending.expression;pending=null;busy=false;updateButtons();display(data.result,expression)}
  };
  current.onerror=event=>{if(current!==worker)return;ready=false;busy=false;$("status").textContent="Erreur du moteur";showError(event.message);updateButtons()};
}
function showError(message){const p=make("p",message||"Calcul impossible.");p.className="error";$("result").replaceChildren(p);$("steps").replaceChildren();$("graph").hidden=true}
function mathNode(markup){
  if(!markup)return null;
  const parsed=new DOMParser().parseFromString('<math xmlns="http://www.w3.org/1998/Math/MathML" display="block">'+markup+'</math>',"application/xml");
  if(parsed.querySelector("parsererror"))return null;
  const allowed=new Set(["math","mrow","mi","mn","mo","mtext","mfrac","msqrt","mroot","msup","msub","msubsup","mover","munder","munderover","mfenced","mtable","mtr","mtd","mspace","mstyle","mpadded","mphantom"]);
  const ns="http://www.w3.org/1998/Math/MathML";
  function clean(node){
    if(node.nodeType===3)return document.createTextNode(node.textContent);
    if(node.nodeType!==1||node.namespaceURI!==ns||!allowed.has(node.localName))return null;
    const el=document.createElementNS(ns,node.localName);
    for(const attr of ["display","mathvariant","stretchy","fence","separator","open","close","separators"])if(node.hasAttribute(attr))el.setAttribute(attr,node.getAttribute(attr));
    for(const child of node.childNodes){const safe=clean(child);if(safe)el.append(safe)}
    return el;
  }
  return clean(parsed.documentElement);
}
function display(result,expression){
  if(result.error){showError(result.error);return}
  const math=mathNode(result.mathml);
  if(math && math.textContent.trim()){
    const area=make("div","");area.className="math-result";area.append(math);
    if(result.unit)area.append(make("span",result.unit));
    $("result").replaceChildren(area);
    const details=make("details","");details.append(make("summary","Texte et LaTeX"),make("pre",result.text),make("pre",result.latex||""));$("result").append(details);
  }else $("result").replaceChildren(make("pre",result.pretty+(result.unit?" "+result.unit:"")));
  $("steps").replaceChildren();
  if(result.steps?.length){const list=make("ol","");for(const step of result.steps)list.append(make("li",step));$("steps").append(make("h3","Méthode"),list)}
  $("graph").hidden=!result.points;if(result.points)draw(result.points);
  history.unshift({expression,text:result.text.slice(0,500)});history=history.slice(0,40);save();
}
function draw(points){
  const canvas=$("graph"),ctx=canvas.getContext("2d"),w=canvas.width,h=canvas.height,pad=45;
  ctx.clearRect(0,0,w,h);const ys=points.map(p=>p[1]).filter(Number.isFinite);if(!ys.length)return;
  const xmin=points[0][0],xmax=points.at(-1)[0];let ymin=Math.min(...ys),ymax=Math.max(...ys);
  if(ymin===ymax){ymin-=1;ymax+=1}
  const X=x=>pad+(x-xmin)/(xmax-xmin)*(w-2*pad),Y=y=>h-pad-(y-ymin)/(ymax-ymin)*(h-2*pad);
  ctx.strokeStyle="#394661";ctx.lineWidth=1;ctx.fillStyle="#a9b5cf";ctx.font="12px system-ui";
  for(let i=0;i<=4;i++){const x=xmin+(xmax-xmin)*i/4,y=ymin+(ymax-ymin)*i/4;ctx.beginPath();ctx.moveTo(X(x),pad);ctx.lineTo(X(x),h-pad);ctx.moveTo(pad,Y(y));ctx.lineTo(w-pad,Y(y));ctx.stroke();ctx.fillText(x.toPrecision(3),X(x)-12,h-20);ctx.fillText(y.toPrecision(3),3,Y(y))}
  ctx.strokeStyle="#a9b9ff";ctx.lineWidth=2;ctx.beginPath();let last=null;
  for(const [x,y] of points){if(y===null){last=null;continue}if(last===null||Math.abs(Y(y)-Y(last))>h/2)ctx.moveTo(X(x),Y(y));else ctx.lineTo(X(x),Y(y));last=y}ctx.stroke();
}
function save(){try{localStorage.setItem("scientifique-history",JSON.stringify(history))}catch{}renderHistory()}
function renderHistory(){$("history").replaceChildren(...history.map(entry=>{const b=make("button",entry.expression+" → "+entry.text);b.className="entry";b.onclick=()=>{$("expression").value=entry.expression;$("expression").focus()};return b}));if(!history.length)$("history").append(make("p","Aucun calcul enregistré."))}
$("clear").onclick=()=>{history=[];save()};
$("form").onsubmit=event=>{event.preventDefault();if(!ready||busy)return;const expression=$("expression").value.trim();if(!expression)return;busy=true;pending={id:++serial,expression};$("result").replaceChildren(make("p","Calcul en cours…"));$("steps").replaceChildren();$("graph").hidden=true;updateButtons();worker.postMessage(pending)};
$("expression").onkeydown=e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();$("form").requestSubmit()}};
$("cancel").onclick=()=>{worker.terminate();pending=null;showError("Calcul annulé.");start()};
showSubject("maths");renderHistory();start();
if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").catch(()=>{});