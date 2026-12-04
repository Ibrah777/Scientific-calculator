"use strict";
const ExerciseModel=(()=>{
  function rng(seed){let state=seed>>>0;return (a,b)=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return a+state%(b-a+1)}}
  const item=(question,command,unit,hints,kind="numerique",units=null)=>({question,command,unit,hints,kind,units:units||[unit]});
  const templates=[
    ["equation","Mathématiques",1,"Équation linéaire",r=>{const a=r(2,9),x=r(-8,8),b=r(-10,10);return item("Résoudre "+a+"x + ("+b+") = "+(a*x+b)+". Donner x.","("+ (a*x+b)+"-("+b+"))/"+a,"1",["Isoler le terme en x.","Diviser par le coefficient de x."])}],
    ["fraction","Mathématiques",1,"Fractions",r=>{const a=r(1,9),b=r(2,12),c=r(1,9),d=r(2,12);return item("Calculer "+a+"/"+b+" + "+c+"/"+d+". Donner une fraction ou une valeur décimale.",a+"/"+b+"+"+c+"/"+d,"1",["Chercher un dénominateur commun.","Additionner les numérateurs."])}],
    ["derivative","Mathématiques",2,"Dérivée polynomiale",r=>{const a=r(2,8),b=r(-7,7),n=r(2,5);const f=a+"*x^"+n+"+("+b+")*x";return item("Dériver f(x) = "+f+".","derivative("+f+",x)","1",["Utiliser (x^n)' = n*x^(n−1).","La dérivée d'un terme linéaire est son coefficient."],"polynome")}],
    ["integral","Mathématiques",3,"Intégrale définie",r=>{const a=r(1,5),b=r(2,5),n=r(1,3);return item("Calculer l'intégrale de "+a+"*x^"+n+" entre 0 et "+b+".","integrate("+a+"*x^"+n+",x,0,"+b+")","1",["Trouver une primitive.","Calculer F(b)−F(0)."])}],
    ["binomial","Mathématiques",3,"Probabilité binomiale",r=>{const n=r(3,8),k=r(1,n-1),p=r(1,4);return item("X suit B("+n+", "+p+"/5). Calculer P(X = "+k+").","binomiale("+n+","+p+"/5,"+k+")","1",["Utiliser le coefficient binomial.","Multiplier par p^k(1−p)^(n−k)."],"numerique",["1","%"])}],
    ["speed","Physique",1,"Vitesse moyenne",r=>{const d=r(30,180),t=r(1,5);return item("Un mobile parcourt "+d+" km en "+t+" h. Calculer sa vitesse moyenne.","convertir("+d+"/"+t+',\"km/h\",\"m/s\")',"m/s",["v = d/t.","Convertir les kilomètres en mètres et les heures en secondes."],"numerique",["m/s","km/h"])}],
    ["force","Physique",1,"Deuxième loi de Newton",r=>{const m=r(2,12),a=r(2,8);return item("Un objet de "+m+" kg subit une accélération de "+a+" m/s². Calculer la résultante des forces.","newton("+m+","+a+")","N",["Utiliser F = ma."])}],
    ["energy","Physique",2,"Énergie cinétique",r=>{const m=r(2,12),v=r(2,15);return item("Calculer l'énergie cinétique d'un objet de masse "+m+" kg à "+v+" m/s.","cinetique("+m+","+v+")","J",["Ec = mv²/2.","Mettre la vitesse au carré avant de multiplier."],"numerique",["J","kJ"])}],
    ["electric","Physique",3,"Énergie électrique",r=>{const u=r(6,24),R=r(2,12),t=r(1,8);return item("Une résistance de "+R+" Ω est soumise à "+u+" V durant "+t+" min. Calculer l'énergie dissipée.","joule("+R+","+u+"/"+R+","+t+"*60)","J",["Calculer I = U/R.","Convertir la durée en secondes, puis utiliser E = RI²t."],"numerique",["J","kJ","kWh"])}],
    ["wave","Physique",2,"Longueur d'onde",r=>{const v=r(30,60)*10,f=r(5,20)*10;return item("Une onde se propage à "+v+" m/s avec une fréquence "+f+" Hz. Calculer λ.",v+"/"+f,"m",["v = λf.","Isoler λ."],"numerique",["m","cm","mm"])}],
    ["matter","Chimie",1,"Quantité de matière",r=>{const M=r(15,60),m=r(1,8)*M;return item("Un échantillon de "+m+" g a une masse molaire de "+M+" g/mol. Calculer n.","n_masse("+m+","+M+")","mol",["n = m/M."],"numerique",["mol","mmol"])}],
    ["concentration","Chimie",1,"Concentration molaire",r=>{const n=r(1,8),v=r(1,5);return item("On dissout "+n+" mmol de soluté dans un volume final de "+v*100+" mL. Calculer C.","concentration("+n+"/1000,"+v+"/10)","mol/L",["Convertir en mol et L.","C = n/V."],"numerique",["mol/L","mmol/L"])}],
    ["dilution","Chimie",2,"Dilution",r=>{const c=r(1,8),v=r(1,5)*10,k=r(2,10);return item("Une solution à "+c+" mol/L est diluée de "+v+" mL à "+v*k+" mL. Calculer la concentration finale.","dilution("+c+","+v+","+v*k+")","mol/L",["La quantité de soluté est conservée.","C1V1 = C2V2."],"numerique",["mol/L","mmol/L"])}],
    ["mass","Chimie",2,"Masse molaire",r=>{const f=["H2O","CO2","NaCl","CaCO3","CH4"][r(0,4)];return item("Calculer la masse molaire de "+f+" avec les masses atomiques nominales du référentiel.","masse("+JSON.stringify(f)+")","g/mol",["Compter chaque type d'atome.","Additionner les masses atomiques pondérées."])}],
    ["ph","Chimie",3,"pH d'un acide fort",r=>{const n=r(2,5);return item("Solution idéale d'un acide fort monoprotique à 10^(-"+n+") mol/L à 25 °C. Estimer le pH.","ph_acide(1e-"+n+")","1",["Pour cette concentration, [H3O+] ≈ C.","pH ≈ −log10(C)."])}],
    ["frequency","SVT",1,"Fréquence relative",r=>{const n=r(5,30),N=n*r(2,8);return item("Dans un échantillon de "+N+" individus, "+n+" possèdent un caractère. Calculer sa fréquence relative.",n+"/"+N,"1",["Fréquence = effectif observé / effectif total."],"numerique",["1","%"])}],
    ["dating","SVT",2,"Datation isotopique",r=>{const h=r(2,6),n=r(1,4);return item("Un isotope de demi-vie "+h+" ans possède une fraction restante de 1/"+2**n+". Calculer l'âge dans un système fermé.","datation(1/"+2**n+","+h+")","an",["Chaque demi-vie divise la quantité restante par deux.","Trouver le nombre de demi-vies écoulées."],"numerique",["an","s"])}],
    ["ecology","SVT",3,"Capture-recapture",r=>{const m=r(20,40),c=r(10,20),R=r(2,6);return item("On marque "+m+" individus, puis on capture "+c+" individus dont "+R+" marqués. Estimer l'effectif avec Chapman.","capture_recapture("+m+","+c+","+R+")","1",["Utiliser ((M+1)(C+1)/(R+1))−1.","Il s'agit d'une estimation, non d'un effectif exact."])}],
    ["echo","SVT",2,"Mesure par écho",r=>{const v=r(14,16)*100,t=r(1,8);return item("Une onde à "+v+" m/s met "+t+" s pour un trajet aller-retour. Calculer la profondeur.","profondeur_echo("+v+","+t+")","m",["Le trajet est aller-retour.","d = vt/2."],"numerique",["m","km"])}],
    ["tectonic","SVT",3,"Vitesse tectonique",r=>{const d=r(20,90),t=r(1,5);return item("Une plaque s'est déplacée de "+d+" km en "+t+" Ma. Calculer la vitesse moyenne en cm/an.","tectonique("+d+","+t+"*1000000)","cm/an",["Convertir les km en cm et les Ma en ans.","Diviser la distance par la durée."])}]
  ];
  function generate(id,seed){
    const t=templates.find(t=>t[0]===id);if(!t||!Number.isInteger(seed)||seed<0||seed>4294967295)throw Error("Exercice inconnu.");
    const q=t[4](rng(seed));return {...q,id,seed,subject:t[1],level:t[2],title:t[3]};
  }
  function gradeCommand(q,answer,unit){
    if(typeof answer!=="string"||!answer.trim()||answer.length>120||!q.units.includes(unit))throw Error("Réponse ou unité invalide.");
    const cmd="corriger_exercice("+[q.command,answer.trim(),unit,q.unit,q.kind].map(JSON.stringify).join(",")+")";
    if(cmd.length>500)throw Error("Réponse trop longue.");return cmd;
  }
  function loadHistory(raw){
    if(!Array.isArray(raw))return [];
    return raw.filter(x=>x&&templates.some(t=>t[0]===x.id)&&typeof x.correct==="boolean"&&Number.isInteger(x.seed)&&x.seed>=0&&x.seed<=4294967295&&typeof x.date==="string").slice(0,200).map(({id,seed,correct,date,reviewed})=>({id,seed,correct,date,...(!correct&&reviewed===true?{reviewed:true}:{})}));
  }
  function stats(history,subject="Toutes"){const rows=history.filter(x=>subject==="Toutes"||templates.find(t=>t[0]===x.id)[1]===subject);return {total:rows.length,correct:rows.filter(x=>x.correct).length}}
  function reviewQueue(history,subject="Toutes",level=0){
    const seen=new Set(),pending=[];
    for(const row of history){
      const key=row.id+":"+row.seed;
      if(seen.has(key))continue;
      seen.add(key);
      const t=templates.find(t=>t[0]===row.id);
      if(t&&!row.correct&&!row.reviewed&&(subject==="Toutes"||t[1]===subject)&&(!level||t[2]===level))pending.push(row);
    }
    return pending;
  }
  function markReviewed(history,id,seed){
    const i=history.findIndex(x=>x.id===id&&x.seed===seed);
    if(i<0||history[i].correct||history[i].reviewed)return history;
    return history.map((row,j)=>j===i?{...row,reviewed:true}:row);
  }
  function createSeries(subject,level,seed){
    const pool=templates.filter(t=>(subject==="Toutes"||t[1]===subject)&&(!level||t[2]===level));
    if(!pool.length||!Number.isInteger(seed)||seed<0||seed>4294967295)throw Error("Série indisponible.");
    const r=rng(seed),questions=[],used=new Map();
    while(questions.length<5){
      const bag=pool.slice();
      for(let i=bag.length-1;i>0;i--){const j=r(0,i);[bag[i],bag[j]]=[bag[j],bag[i]]}
      if(bag.length>1&&bag[0][0]===questions.at(-1)?.id)[bag[0],bag[1]]=[bag[1],bag[0]];
      for(const [id] of bag){
        if(questions.length===5)break;
        const seen=used.get(id)||new Set();let variant=r(0,4294967295),question=generate(id,variant);
        for(let tries=0;tries<24&&seen.has(question.question);tries++){
          variant=r(0,4294967295);question=generate(id,variant);
        }
        seen.add(question.question);used.set(id,seen);questions.push(question);
      }
    }
    return questions;
  }
  const outcomes=["correct","incorrect","revealed","skipped"];
  function seriesSnapshot({subject,level,index,questions,results}){
    return {subject,level,index,questions:questions.map(({id,seed})=>({id,seed})),outcomes:results.map(row=>row.outcome)};
  }
  function loadSeries(raw,completed=false){
    if(!raw||!Number.isInteger(raw.level)||raw.level<0||raw.level>3||
      !Number.isInteger(raw.index)||raw.index<0||raw.index>=5||!Array.isArray(raw.questions)||raw.questions.length!==5||
      !Array.isArray(raw.outcomes)||(completed?(raw.index!==4||raw.outcomes.length!==5):![raw.index,raw.index+1].includes(raw.outcomes.length))||
      raw.outcomes.some((outcome,i)=>!outcomes.includes(outcome)||(!completed&&i===raw.index&&outcome==="skipped")))return null;
    try{
      const questions=raw.questions.map(({id,seed})=>generate(id,seed));
      if(!questions.every(q=>(raw.subject==="Toutes"||q.subject===raw.subject)&&(!raw.level||q.level===raw.level)))return null;
      const results=raw.outcomes.map((outcome,i)=>({title:questions[i].title,outcome}));
      return {subject:raw.subject,level:raw.level,index:raw.index,questions,results};
    }catch{return null}
  }
  function seriesReviewQueue(series,history){
    const pending=new Map(reviewQueue(history).map(row=>[row.id+":"+row.seed,row]));
    const queue=[];
    series.results.forEach(({outcome},i)=>{
      if(outcome!=="incorrect"&&outcome!=="revealed")return;
      const {id,seed}=series.questions[i],key=id+":"+seed;
      if(pending.has(key)){queue.push(pending.get(key));pending.delete(key)}
    });
    return queue;
  }
  function seriesTotals(results){
    const totals={correct:0,incorrect:0,revealed:0,skipped:0};
    for(const row of results)if(Object.hasOwn(totals,row.outcome))totals[row.outcome]++;
    return totals;
  }
  return {templates:templates.map(t=>t.slice(0,4)),generate,gradeCommand,loadHistory,stats,reviewQueue,markReviewed,createSeries,seriesTotals,seriesSnapshot,loadSeries,seriesReviewQueue};
})();
if(typeof module!=="undefined")module.exports=ExerciseModel;
