"use strict";
const LabModels=(()=>{
  const g=9.80665, N=300, pi=Math.PI;
  const param=(name,unit,min,max,step,value)=>({name,unit,min,max,step,value});
  const sample=(end,f)=>Array.from({length:N+1},(_,i)=>{const t=end*i/N;return [t,f(t)]});
  const series=(name,points)=>({name,points});
  const metric=(name,value,unit)=>({name,value,unit});
  function ph(a,b){const d=a-b;const root=Math.sqrt(d*d+4e-14);return -Math.log10(d>=0?(d+root)/2:2e-14/(root-d))}
  const models={
    pendule:{title:"Pendule simple",subject:"Physique",formula:"θ(t) = θ₀ cos(√(g/L)t)",note:"Petits angles, masse ponctuelle, pivot sans frottement.",x:"Temps (s)",y:"Angle (°)",params:[param("Longueur","m",.2,3,.1,1),param("Angle initial","°",1,15,1,10)],run:([l,a])=>{
      const w=Math.sqrt(g/l),t=2*pi/w;
      return {series:[series("Angle",sample(3*t,x=>a*Math.cos(w*x)))],metrics:[metric("Période",t,"s"),metric("Pulsation",w,"rad/s")]};
    }},
    ressort:{title:"Oscillateur masse-ressort",subject:"Physique",formula:"x(t) = A cos(√(k/m)t)",note:"Ressort idéal, mouvement horizontal non amorti, lâcher sans vitesse.",x:"Temps (s)",y:"Position (m)",params:[param("Masse","kg",.1,5,.1,1),param("Raideur","N/m",5,100,5,20),param("Amplitude","m",.05,.5,.05,.2)],run:([m,k,a])=>{
      const w=Math.sqrt(k/m),t=2*pi/w;
      return {series:[series("Position",sample(3*t,x=>a*Math.cos(w*x)))],metrics:[metric("Période",t,"s"),metric("Énergie mécanique",k*a*a/2,"J")]};
    }},
    circuit:{title:"Circuit RC",subject:"Physique",formula:"Uc(t) = U(1 − exp(−t/RC))",note:"Charge d'un condensateur initialement vide par une source continue idéale.",x:"Temps (ms)",y:"Tension (V)",params:[param("Résistance","kΩ",1,20,1,5),param("Capacité","µF",1,100,1,20),param("Tension source","V",1,12,.5,5)],run:([r,c,u])=>{
      const tau=r*c;
      return {series:[series("Condensateur",sample(5*tau,t=>u*(-Math.expm1(-t/tau)))),series("Résistance",sample(5*tau,t=>u*Math.exp(-t/tau)))],metrics:[metric("Constante de temps",tau,"ms"),metric("Courant initial",u/r,"mA")]};
    }},
    optique:{title:"Réfraction et réflexion totale",subject:"Physique",formula:"n₁ sin(i) = n₂ sin(r)",note:"Interface plane, milieux homogènes isotropes ; aucun rayon transmis au-delà de l'angle critique.",x:"Incidence (°)",y:"Réfraction (°)",params:[param("Indice incident","",1,2.5,.05,1.5),param("Indice transmis","",1,2.5,.05,1),param("Incidence","°",0,89,1,30)],run:([n1,n2,i])=>{
      const refract=a=>{const r=n1/n2*Math.sin(a*pi/180);return r>1+1e-12?null:Math.asin(Math.min(1,r))*180/pi};
      const r=refract(i),crit=n1>n2?Math.asin(n2/n1)*180/pi:null;
      return {series:[series("Angle réfracté",sample(90,refract))],markers:r===null?[]:[[i,r]],metrics:[metric("Réfraction",r===null?"Réflexion totale":r,r===null?"":"°"),metric("Angle critique",crit===null?"Aucun":crit,crit===null?"":"°")]};
    }},
    ondes:{title:"Interférences de deux ondes",subject:"Physique",formula:"y = A sin(kx) + A sin(kx + φ)",note:"Deux ondes sinusoïdales de même longueur d'onde et amplitude, coupe spatiale à un instant fixé.",x:"Position (m)",y:"Déplacement (m)",params:[param("Amplitude","m",.1,1,.1,.5),param("Longueur d'onde","m",.2,2,.1,1),param("Déphasage","°",0,360,5,90)],run:([a,l,phase])=>{
      const k=2*pi/l,p=phase*pi/180;
      return {series:[series("Onde 1",sample(3*l,x=>a*Math.sin(k*x))),series("Onde 2",sample(3*l,x=>a*Math.sin(k*x+p))),series("Somme",sample(3*l,x=>a*(Math.sin(k*x)+Math.sin(k*x+p))))],metrics:[metric("Amplitude résultante",2*a*Math.abs(Math.cos(p/2)),"m"),metric("Nombre d'onde",k,"rad/m")]};
    }},
    titrage:{title:"Titrage acide fort / base forte",subject:"Chimie",formula:"n(H₃O⁺) − n(OH⁻) ; Kw = 10⁻¹⁴",note:"Solutions idéales monoprotiques à 25 °C ; bilan de charge avec autoprotolyse de l'eau.",x:"Volume de base (mL)",y:"pH",params:[param("Concentration acide","mol/L",.01,.2,.01,.1),param("Volume acide","mL",5,50,1,20),param("Concentration base","mol/L",.01,.2,.01,.1),param("Volume ajouté","mL",0,100,.5,15)],run:([a,va,b,vb])=>{
      const eq=a*va/b,at=v=>ph(a*va/(va+v),b*v/(va+v)),points=sample(Math.max(2*eq,vb,10),at);
      points.push([eq,7]);points.sort((a,b)=>a[0]-b[0]);
      return {series:[series("pH",points)],markers:[[vb,at(vb)],[eq,7]],metrics:[metric("pH actuel",at(vb),""),metric("Équivalence",eq,"mL")]};
    }},
    enzyme:{title:"Cinétique enzymatique",subject:"SVT",formula:"v = Vmax[S] / (Km + [S])",note:"Michaelis-Menten, vitesse initiale d'une réaction simple à un substrat.",x:"Substrat (mmol/L)",y:"Vitesse (µmol/min)",params:[param("Vmax","µmol/min",1,20,1,10),param("Km","mmol/L",.1,5,.1,2),param("Substrat","mmol/L",0,20,.1,2)],run:([v,k,s])=>{
      const at=x=>v*x/(k+x);
      return {series:[series("Vitesse",sample(Math.max(5*k,s),at))],markers:[[s,at(s)]],metrics:[metric("Vitesse actuelle",at(s),"µmol/min"),metric("Saturation relative",100*s/(k+s),"%")]};
    }},
    selection:{title:"Sélection naturelle",subject:"SVT",formula:"p′ = (p²wAA + pqwAa) / w̄",note:"Population diploïde à accouplement aléatoire, sélection seule, sans dérive ni migration.",x:"Générations",y:"Fréquence allélique",params:[param("Fréquence initiale A","",.01,.99,.01,.5),param("Valeur sélective AA","",.1,1,.05,1),param("Valeur sélective Aa","",.1,1,.05,.9),param("Valeur sélective aa","",.1,1,.05,.7),param("Générations","",10,200,10,50)],run:([p,a,b,c,n])=>{
      const aa=[[0,p]],bb=[[0,1-p]];
      for(let i=1;i<=n;i++){const q=1-p;p=(p*p*a+p*q*b)/(p*p*a+2*p*q*b+q*q*c);aa.push([i,p]);bb.push([i,1-p])}
      return {series:[series("Allèle A",aa),series("Allèle a",bb)],metrics:[metric("Fréquence finale A",p,""),metric("Fréquence finale a",1-p,"")]};
    }},
    ecosysteme:{title:"Proies et prédateurs",subject:"SVT",formula:"x′ = αx − βxy ; y′ = δxy − γy",note:"Lotka-Volterra idéal, populations continues sans capacité limite ; intégration RK4 en variables logarithmiques.",x:"Temps (unités arbitraires)",y:"Population (unités arbitraires)",params:[param("Proies initiales","",5,100,5,40),param("Prédateurs initiaux","",5,50,5,10),param("Croissance des proies α","",.1,1,.05,.6),param("Mortalité des prédateurs γ","",.1,1,.05,.4)],run:([x,y,a,c])=>{
      const b=.025,d=.0125,end=30,dt=.01;let u=Math.log(x),v=Math.log(y);
      const prey=[[0,x]],pred=[[0,y]],f=(u,v)=>[a-b*Math.exp(v),d*Math.exp(u)-c];
      for(let i=1;i<=3000;i++){const k1=f(u,v),k2=f(u+dt*k1[0]/2,v+dt*k1[1]/2),k3=f(u+dt*k2[0]/2,v+dt*k2[1]/2),k4=f(u+dt*k3[0],v+dt*k3[1]);u+=dt*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6;v+=dt*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6;if(!Number.isFinite(u)||!Number.isFinite(v))throw Error("Intégration numérique instable.");if(i%10===0){prey.push([i*dt,Math.exp(u)]);pred.push([i*dt,Math.exp(v)])}}
      return {series:[series("Proies",prey),series("Prédateurs",pred)],metrics:[metric("Équilibre proies",c/d,""),metric("Équilibre prédateurs",a/b,"")]};
    }}
  };
  function evaluate(key,values){
    const m=models[key];
    if(!m||!Array.isArray(values)||values.length!==m.params.length||values.some((v,i)=>!Number.isFinite(v)||v<m.params[i].min-1e-9||v>m.params[i].max+1e-9))throw Error("Paramètres hors limites.");
    const result=m.run(values);
    if(result.series.some(s=>s.points.some(([x,y])=>!Number.isFinite(x)||(y!==null&&!Number.isFinite(y)))))throw Error("Résultat numérique non fini.");
    return result;
  }
  return {models,evaluate,ph};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=LabModels;
