"use strict";
(()=>{
const M=ExerciseModel,$=id=>document.getElementById(id),make=(tag,text)=>{const a=document.createElement(tag);if(text!==undefined)a.textContent=text;return a};
const key="scientific-exercise-history-v1",seriesKey="scientific-exercise-series-v1",summaryKey="scientific-exercise-summary-v1";
let history=[];try{history=M.loadHistory(JSON.parse(localStorage.getItem(key)||"[]"))}catch{}
let q=null,hints=0,worker=null,ready=false,busy=false,id=0,timeout=null,boot=null,graded=false,revealed=false,reviewing=false,series=null;
function status(text){$("exStatus").textContent=text}
function feedback(text,cls=""){$("exFeedback").textContent=text;$("exFeedback").className=cls}
function save(){try{localStorage.setItem(key,JSON.stringify(history))}catch{status("Stockage local indisponible")}}
function readSeries(storageKey,completed=false){
 try{return M.loadSeries(JSON.parse(localStorage.getItem(storageKey)),completed)}catch{return null}
}
let summary=readSeries(summaryKey,true);
function saveSummary(){
 try{
   if(summary)localStorage.setItem(summaryKey,JSON.stringify(M.seriesSnapshot(summary)));
   else localStorage.removeItem(summaryKey);
 }catch{status("Stockage local indisponible")}
}
function saveSeries(){
 try{
   if(series)localStorage.setItem(seriesKey,JSON.stringify(M.seriesSnapshot(series)));
   else localStorage.removeItem(seriesKey);
   $("exSeriesStorage").hidden=true;
 }catch{$("exSeriesStorage").hidden=false}
}
function pending(){return M.reviewQueue(history,$("exSubject").value,Number($("exLevel").value))}
function nextReview(){return pending().find(row=>!reviewing||revealed||row.id!==q?.id||row.seed!==q?.seed)}
function stats(){const s=M.stats(history,$("exSubject").value);$("exStats").textContent=s.correct+" / "+s.total+" exercices réussis au premier essai";$("exProgress").max=Math.max(1,s.total);$("exProgress").value=s.correct;const count=pending().length;$("exReviewCount").textContent=count===0?"Aucun exercice à revoir pour ces filtres.":count===1?"1 exercice à revoir pour ces filtres.":count+" exercices à revoir pour ces filtres."}
function summaryQueue(){return summary?M.seriesReviewQueue(summary,history):[]}
function nextSummaryReview(queue){return queue.find(row=>!reviewing||revealed||row.id!==q?.id||row.seed!==q?.seed)}
function buttons(){
 const active=!!series,queue=summaryQueue();
 $("exSeriesRecapReview").disabled=busy||active||!nextSummaryReview(queue);
 $("exSeriesRecapReview").hidden=queue.length===0;
 $("exSeriesRecapCount").textContent=queue.length===0?"Aucun exercice de cette série à revoir.":queue.length===1?"1 exercice de cette série à revoir.":queue.length+" exercices de cette série à revoir.";
 $("exReview").disabled=busy||active||!nextReview();$("exClear").disabled=busy||active;
 $("exCheck").disabled=!ready||busy||!q||revealed||(active&&graded);
 $("exReveal").disabled=!ready||busy||!q||revealed;$("exCancel").disabled=!busy;
 $("exRetry").hidden=ready||busy;
 for(const x of ["exNew","exSubject","exLevel","exType","exSeriesStart"])$(x).disabled=busy||active;
 for(const x of ["exAnswer","exUnit"])$(x).disabled=busy||(active&&graded);
 $("exSeriesProgress").hidden=!active;$("exSeriesNext").hidden=!active;$("exSeriesStop").hidden=!active;
 $("exSeriesNext").disabled=busy;$("exSeriesStop").disabled=busy;
 if(active){
   $("exSeriesProgress").textContent="Série : exercice "+(series.index+1)+" / "+series.questions.length;
   $("exSeriesNext").textContent=graded?(series.index===series.questions.length-1?"Voir le bilan":"Exercice suivant"):"Passer cet exercice";
 }
}
function start(){clearTimeout(timeout);clearTimeout(boot);worker?.terminate();ready=false;busy=false;buttons();status("Chargement de SymPy…");$("exRetry").hidden=true;let w;try{w=new Worker("worker.js")}catch(error){fail(error.message);return}worker=w;boot=setTimeout(()=>{if(worker===w)fail("Chargement trop long.")},120000);w.onmessage=({data})=>{if(worker!==w)return;if(data.type==="ready"){clearTimeout(boot);ready=true;status("Moteur prêt");buttons()}else if(data.type==="fatal")fail(data.error)};w.onerror=e=>{if(w===worker)fail(e.message||"Erreur du moteur")}}
function fail(message){clearTimeout(timeout);clearTimeout(boot);worker?.terminate();worker=null;ready=false;busy=false;status("Moteur indisponible");feedback(message,"ex-incorrect");buttons()}
function send(expression,done){
 if(!ready||busy)return;busy=true;buttons();const w=worker,request=++id;
 timeout=setTimeout(()=>{if(worker===w)fail("Calcul interrompu après 45 secondes.")},45000);
 w.onmessage=({data})=>{if(worker!==w||data.type!=="result"||data.id!==request)return;clearTimeout(timeout);busy=false;buttons();if(data.result.error){feedback(data.result.error,"ex-incorrect");return}done(data.result)};
 w.postMessage({id:request,expression,mode:"commande"});
}
function variants(){
 const subject=$("exSubject").value,level=Number($("exLevel").value),current=$("exType").value;
 const options=M.templates.filter(t=>(subject==="Toutes"||t[1]===subject)&&(!level||t[2]===level));
 $("exType").replaceChildren(...options.map(t=>{const o=make("option",t[3]);o.value=t[0];return o}));
 if(options.some(t=>t[0]===current))$("exType").value=current;
 stats();newExercise()
}
function newExercise(){
 if(busy||series)return;const t=$("exType").value;if(!t)return;
 const seed=crypto.getRandomValues(new Uint32Array(1))[0];showExercise(M.generate(t,seed));
}
function showExercise(exercise,review=false){
 q=exercise;reviewing=review;hints=0;graded=false;revealed=false;
 $("exReviewNote").hidden=!review;
 $("exMeta").textContent=q.subject+" · Niveau "+q.level;$("exTitle").textContent=q.title;$("exQuestion").textContent=q.question;
 $("exAnswer").value="";$("exAnswer").placeholder=q.kind==="polynome"?"Ex. 3*x^2 + 2":"Ex. 3/2 ou 1.5";
 $("exUnit").replaceChildren(...q.units.map(u=>{const o=make("option",u==="1"?"Sans unité":u);o.value=u;return o}));
 $("exHints").replaceChildren();$("exCorrection").hidden=true;feedback("");buttons()
}
function track(correct,outcome=correct?"correct":"incorrect"){
 if(reviewing){
   if(correct){
     const updated=M.markReviewed(history,q.id,q.seed);
     if(updated!==history){history=updated;save();stats();buttons()}
   }
   return;
 }
 if(graded)return;graded=true;
 if(series)series.results.push({title:q.title,outcome});
 history.unshift({id:q.id,seed:q.seed,correct,date:new Date().toISOString()});history=history.slice(0,200);save();if(series)saveSeries();stats();buttons()}
$("exForm").onsubmit=e=>{e.preventDefault();if(!q||revealed||(series&&graded))return;try{const answer=$("exAnswer").value.trim().replace(/(?<=\d),(?=\d)/g,".");send(M.gradeCommand(q,answer,$("exUnit").value),r=>{track(r.correct===true);feedback(r.correct?(reviewing?"Réponse correcte. Exercice révisé.":"Réponse correcte."):"À corriger : vérifie la méthode et les unités.",r.correct?"ex-correct":"ex-incorrect")})}catch(error){feedback(error.message,"ex-incorrect")}};
$("exHint").onclick=()=>{if(!q)return;if(hints<q.hints.length)$("exHints").append(make("li",q.hints[hints++]));else feedback("Tous les indices sont affichés.")};
$("exReveal").onclick=()=>{if(!q)return;send(q.command,r=>{track(false,"revealed");revealed=true;$("exCorrection").hidden=false;$("exResult").textContent=r.text+(q.unit==="1"?"":" "+q.unit);$("exSteps").replaceChildren(...(r.steps?.length?r.steps:["Calcul : "+q.command]).map(s=>make("li",s)));$("exOpen").href="index.html?commande="+encodeURIComponent(q.command);feedback("Correction affichée.");buttons()})};
$("exCancel").onclick=()=>{feedback("Calcul annulé.");start()};$("exRetry").onclick=start;$("exNew").onclick=newExercise;$("exType").onchange=newExercise;$("exSubject").onchange=variants;$("exLevel").onchange=variants;
function openReview(row){
 $("exType").value=row.id;showExercise(M.generate(row.id,row.seed),true);
 $("exAnswer").focus();
}
$("exReview").onclick=()=>{
 if(busy||series)return;
 const row=nextReview();if(row)openReview(row);
};
$("exSeriesRecapReview").onclick=()=>{
 if(!summary||busy||series)return;
 const row=nextSummaryReview(summaryQueue());if(!row)return;
 if($("exSubject").value!==summary.subject||Number($("exLevel").value)!==summary.level){
   $("exSubject").value=summary.subject;$("exLevel").value=String(summary.level);variants();
 }
 openReview(row);
};
function showSummary(){
 if(!summary||series){$("exSeriesSummary").hidden=true;return}
 const {results}=summary,counts=M.seriesTotals(results),labels={correct:"Réussi",incorrect:"À revoir",revealed:"Correction consultée",skipped:"Passé"};
 $("exSeriesScore").textContent=counts.correct+" / "+results.length+" au premier essai";
 $("exSeriesDetails").replaceChildren(...results.map(row=>make("li",row.title+" : "+labels[row.outcome])));
 $("exSeriesSummary").hidden=false;buttons();
}
function showSeriesQuestion(restoring=false){
 const question=series.questions[series.index];
 $("exType").value=question.id;showExercise(question);
 if(restoring){
   const outcome=series.results[series.index]?.outcome;
   graded=!!outcome;
   const messages={correct:"Réponse correcte déjà comptée.",incorrect:"Premier essai déjà compté. Tu peux revoir la correction.",revealed:"Correction déjà consultée. Tu peux l’afficher de nouveau."};
   feedback(outcome?messages[outcome]:"Série reprise à l’exercice "+(series.index+1)+".",outcome==="correct"?"ex-correct":"");
   buttons();
 }else $("exAnswer").focus();
}
$("exSeriesStart").onclick=()=>{
 if(busy||series)return;
 try{
   const seed=crypto.getRandomValues(new Uint32Array(1))[0];
   const subject=$("exSubject").value,level=Number($("exLevel").value);
   const questions=M.createSeries(subject,level,seed);
   series={subject,level,questions,index:0,results:[]};saveSeries();$("exSeriesSummary").hidden=true;showSeriesQuestion();
 }catch(error){feedback(error.message,"ex-incorrect")}
};
$("exSeriesNext").onclick=()=>{
 if(!series||busy)return;
 if(!graded)series.results.push({title:q.title,outcome:"skipped"});
 if(series.index+1<series.questions.length){series.index++;saveSeries();showSeriesQuestion();return}
 summary=series;saveSummary();series=null;saveSeries();newExercise();
 showSummary();$("exSeriesSummaryTitle").focus();
};
$("exSeriesStop").onclick=()=>{
 if(!series||busy)return;
 series=null;saveSeries();newExercise();showSummary();feedback("Série arrêtée. Les essais déjà évalués restent dans la progression locale.");
 $("exSeriesStart").focus();
};
$("exClear").onclick=()=>{
 if(confirm("Effacer les statistiques, les exercices à revoir et le dernier bilan ?")){
   history=[];summary=null;save();saveSummary();showSummary();stats();
   if(reviewing)newExercise();else buttons();
 }
};
const savedSeries=readSeries(seriesKey);
if(savedSeries){
 $("exSubject").value=savedSeries.subject;$("exLevel").value=String(savedSeries.level);
 variants();series=savedSeries;showSeriesQuestion(true);
}else{
 if(summary){
   $("exSubject").value=summary.subject;$("exLevel").value=String(summary.level);
 }
 variants();showSummary();
}
start();
})();
