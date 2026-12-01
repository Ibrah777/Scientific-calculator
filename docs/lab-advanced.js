"use strict";
// Bounded, deterministic teaching models. All integrations use fixed steps.
const AdvancedLab=(()=>{
 const pi=Math.PI,g=9.80665;
 const p=(name,unit,min,max,step,value)=>({name,unit,min,max,step,value});
 const metric=(name,value,unit="")=>({name,value,unit});
 const series=(name,points)=>({name,points});
 const sample=(end,f,start=0)=>Array.from({length:301},(_,i)=>{const x=start+(end-start)*i/300;return [x,f(x)]});
 function rk4(y,h,f){const add=(a,b,k)=>a.map((v,i)=>v+k*b[i]),a=f(y),b=f(add(y,a,h/2)),c=f(add(y,b,h/2)),d=f(add(y,c,h));return y.map((v,i)=>v+h*(a[i]+2*b[i]+2*c[i]+d[i])/6)}
 function sinc(x){return Math.abs(x)<1e-8?1:Math.sin(x)/x}
 function seedRandom(seed){let state=seed>>>0;return ()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}}
 const models={
 projectile_drag:{title:"Projectile avec résistance de l’air",subject:"Physique",formula:"v′ = −g eᵧ − kv ; k = b/m",note:"Frottement linéaire idéal, sol horizontal, sans vent. Trajectoire jusqu’au premier impact ; pas de modèle aérodynamique réel.",x:"Distance horizontale (m)",y:"Altitude (m)",params:[p("Vitesse initiale","m/s",5,60,1,25),p("Angle","°",5,85,1,45),p("Frottement par masse","s⁻¹",0,1,.05,.15)],run:([v,angle,k])=>{
   const vx=v*Math.cos(angle*pi/180),vy=v*Math.sin(angle*pi/180);
   const at=t=>{if(k===0)return [vx*t,vy*t-g*t*t/2];const q=-Math.expm1(-k*t)/k;return [vx*q,(vy+g/k)*q-g*t/k]};
   let lo=vy/g/100,hi=2*vy/g+1;while(at(hi)[1]>0&&hi<1000)hi*=2;
   for(let i=0;i<60;i++){const m=(lo+hi)/2;if(at(m)[1]>0)lo=m;else hi=m}
   const end=(lo+hi)/2,peak=k===0?vy/g:Math.log1p(k*vy/g)/k,points=Array.from({length:301},(_,i)=>at(end*i/300));points.at(-1)[1]=0;
   return {series:[series("Trajectoire",points)],markers:[at(peak)],metrics:[metric("Portée",at(end)[0],"m"),metric("Altitude maximale",at(peak)[1],"m"),metric("Durée du vol",end,"s")]};
 }},
 collision:{title:"Collision rectiligne de deux masses",subject:"Physique",formula:"m₁u₁ + m₂u₂ = m₁v₁ + m₂v₂ ; v₂ − v₁ = e(u₁ − u₂)",note:"Choc instantané 1D entre deux masses isolées, masse 1 à gauche. Les vitesses initiales assurent le rapprochement. Temps relatif au choc.",x:"Temps relatif (s)",y:"Vitesse (m/s)",params:[p("Masse 1","kg",1,10,1,2),p("Masse 2","kg",1,10,1,3),p("Vitesse 1","m/s",1,12,1,6),p("Vitesse 2","m/s",-8,0,1,-2),p("Restitution e","",0,1,.05,.8)],run:([m,n,u,w,e])=>{
   const v=(m*u+n*w-n*e*(u-w))/(m+n),z=v+e*(u-w),before=.5*(m*u*u+n*w*w),after=.5*(m*v*v+n*z*z);
   return {series:[series("Masse 1",[[-1,u],[0,u],[0,v],[1,v]]),series("Masse 2",[[-1,w],[0,w],[0,z],[1,z]])],metrics:[metric("Vitesse finale 1",v,"m/s"),metric("Vitesse finale 2",z,"m/s"),metric("Énergie dissipée",Math.max(0,before-after),"J"),metric("Écart de quantité de mouvement",m*v+n*z-m*u-n*w,"kg·m/s")]};
 }},
 amortissement:{title:"Oscillateur amorti",subject:"Physique",formula:"mx″ + bx′ + kx = 0",note:"Ressort linéaire, frottement visqueux, déplacement initial sans vitesse. Solution analytique des trois régimes.",x:"Temps (s)",y:"Position (m)",params:[p("Masse","kg",.5,4,.5,1),p("Raideur","N/m",4,36,1,16),p("Amortissement","kg/s",0,24,1,4),p("Amplitude","m",.1,1,.1,.5)],run:([m,k,b,a])=>{
   const gamma=b/(2*m),w0=Math.sqrt(k/m),delta=w0*w0-gamma*gamma;let at,regime;
   if(Math.abs(delta)<1e-10){regime="Critique";at=t=>a*Math.exp(-gamma*t)*(1+gamma*t)}
   else if(delta>0){regime=gamma===0?"Non amorti":"Sous-amorti";const w=Math.sqrt(delta);at=t=>a*Math.exp(-gamma*t)*(Math.cos(w*t)+gamma/w*Math.sin(w*t))}
   else{regime="Sur-amorti";const d=Math.sqrt(-delta),r1=-w0*w0/(gamma+d),r2=-gamma-d;at=t=>a*(-r2*Math.exp(r1*t)+r1*Math.exp(r2*t))/(r1-r2)}
   return {series:[series("Position",sample(8,at))],metrics:[metric("Régime",regime),metric("Pulsation propre",w0,"rad/s"),metric("Amortissement relatif",gamma/w0)]};
 }},
 rlc_transient:{title:"Circuit RLC : réponse à un échelon",subject:"Physique",formula:"LC Uc″ + RC Uc′ + Uc = U",note:"RLC série idéal, condensateur déchargé et courant initial nul. Réponse indicielle analytique.",x:"Temps (ms)",y:"Tension (V)",params:[p("Résistance","Ω",0,150,5,20),p("Inductance","mH",10,100,5,50),p("Capacité","µF",5,100,5,20),p("Tension source","V",1,12,1,5)],run:([r,l,c,u])=>{
   l*=.001;c*=1e-6;const w0=1/Math.sqrt(l*c),gamma=r/(2*l),d=w0*w0-gamma*gamma;let at,regime;
   if(Math.abs(d)<1e-8*w0*w0){regime="Critique";at=t=>u*(1-Math.exp(-gamma*t)*(1+gamma*t))}
   else if(d>0){regime=r===0?"Non amorti":"Sous-amorti";const w=Math.sqrt(d);at=t=>u*(1-Math.exp(-gamma*t)*(Math.cos(w*t)+gamma/w*Math.sin(w*t)))}
   else{regime="Sur-amorti";const w=Math.sqrt(-d),a=-w0*w0/(gamma+w),b=-gamma-w;at=t=>u*(1-(-b*Math.exp(a*t)+a*Math.exp(b*t))/(a-b))}
   const end=Math.max(8/w0,8*2*pi/w0, gamma>w0?8/(w0*w0/(gamma+Math.sqrt(-d))):0);
   return {series:[series("Condensateur",sample(end*1000,t=>at(t/1000))),series("Source",sample(end*1000,()=>u))],metrics:[metric("Régime",regime),metric("Fréquence propre",w0/(2*pi),"Hz"),metric("Résistance critique",2*Math.sqrt(l/c),"Ω")]};
 }},
 orbit_verlet:{title:"Orbite numérique autour de la Terre",subject:"Physique",formula:"r″ = −μr/|r|³ ; intégration velocity-Verlet",note:"Terre sphérique ponctuelle, satellite test sans frottements. Périastre initial ≥ 8000 km ; trajectoire cartésienne échantillonnée sur une période képlérienne.",x:"x (km)",y:"y (km)",params:[p("Périastre initial","km",8000,20000,1000,10000),p("Excentricité","",0,.6,.05,.3)],run:([rp,e])=>{
   const mu=398600.4418,a=rp/(1-e),period=2*pi*Math.sqrt(a**3/mu),h=period/6000;let x=rp,y=0,vx=0,vy=Math.sqrt(mu*(1+e)/rp);
   const energy=()=>.5*(vx*vx+vy*vy)-mu/Math.hypot(x,y),angular=()=>x*vy-y*vx,E0=energy(),L0=angular();
   const acceleration=(x,y)=>{const f=-mu/Math.hypot(x,y)**3;return [f*x,f*y]};
   const points=[[x,y]];let err=0,errL=0,minR=rp,maxR=rp;
   for(let i=1;i<=6000;i++){const [ax,ay]=acceleration(x,y);x+=vx*h+.5*ax*h*h;y+=vy*h+.5*ay*h*h;const [bx,by]=acceleration(x,y);vx+=.5*(ax+bx)*h;vy+=.5*(ay+by)*h;err=Math.max(err,Math.abs((energy()-E0)/E0));errL=Math.max(errL,Math.abs((angular()-L0)/L0));const radius=Math.hypot(x,y);minR=Math.min(minR,radius);maxR=Math.max(maxR,radius);if(i%20===0)points.push([x,y])}
   return {series:[series("Orbite",points)],markers:[[0,0]],equalAxes:true,parametric:true,metrics:[metric("Période théorique",period/3600,"h"),metric("Périastre numérique",minR,"km"),metric("Apoastre numérique",maxR,"km"),metric("Écart relatif max. énergie",err),metric("Écart relatif max. moment cinétique",errL)]};
 }},
 diffraction:{title:"Diffraction et fentes de Young",subject:"Physique",formula:"I/I₀ = sinc²(πa sinθ/λ) cos²(πd sinθ/λ)",note:"Deux fentes identiques, Fraunhofer, onde monochromatique, écran plan. Intensité normalisée, pas de mesure photométrique.",x:"Position sur l’écran (mm)",y:"Intensité relative",params:[p("Longueur d’onde","nm",400,700,10,550),p("Largeur d’une fente","µm",20,80,5,40),p("Écartement des centres","µm",100,500,20,200),p("Distance écran","m",.5,3,.1,1)],run:([lambda,a,d,L])=>{
   lambda*=1e-9;a*=1e-6;d*=1e-6;const fringe=lambda*L/d*1000,span=4*fringe;
   const at=x=>{const theta=Math.atan(x/1000/L),q=pi*Math.sin(theta)/lambda;return sinc(a*q)**2*Math.cos(d*q)**2};
   return {series:[series("Interférences",sample(span,at,-span))],metrics:[metric("Interfrange petits angles",fringe,"mm"),metric("Premier zéro de l’enveloppe",L*Math.tan(Math.asin(lambda/a))*1000,"mm")]};
 }},
 gaz_compression:{title:"Compression et détente d’un gaz parfait",subject:"Physique",formula:"pV = nRT ; pVᵞ = constante (adiabatique réversible)",note:"Gaz parfait, trajectoires isotherme et adiabatique réversibles issues du même état. Comparaison p(V), travail fourni par le gaz signé.",x:"Volume (L)",y:"Pression (kPa)",params:[p("Quantité","mol",.1,2,.1,1),p("Température initiale","K",250,500,10,300),p("Volume initial","L",5,20,1,10),p("Rapport Vfinal/Vinitial","",.5,3,.1,2),p("Coefficient γ","",1.2,1.67,.01,1.4)],run:([n,T,V,ratio,gamma])=>{
   const R=8.31446261815324,P=n*R*T/V,vf=V*ratio,lo=Math.min(V,vf),hi=Math.max(V,vf);
   const iso=v=>P*V/v,adia=v=>P*(V/v)**gamma;
   return {series:[series("Isotherme",sample(hi,iso,lo)),series("Adiabatique",sample(hi,adia,lo))],markers:[[vf,iso(vf)],[vf,adia(vf)]],metrics:[metric("Travail isotherme",n*R*T*Math.log(ratio),"J"),metric("Travail adiabatique",(P*V-adia(vf)*vf)/(gamma-1),"J"),metric("Température finale adiabatique",T*ratio**(1-gamma),"K")]};
 }},
 calorimetrie:{title:"Échange thermique entre deux corps",subject:"Physique",formula:"C₁T₁′ = −K(T₁−T₂) ; C₂T₂′ = K(T₁−T₂)",note:"Deux corps à températures uniformes, capacités thermiques constantes, système isolé sans changement de phase.",x:"Temps (s)",y:"Température (°C)",params:[p("Capacité thermique 1","J/K",100,1000,50,400),p("Capacité thermique 2","J/K",100,1000,50,600),p("Température 1","°C",30,90,5,80),p("Température 2","°C",0,30,5,20),p("Conductance thermique","W/K",1,30,1,10)],run:([c,d,a,b,k])=>{
   const eq=(c*a+d*b)/(c+d),tau=1/(k*(1/c+1/d)),at=t=>(a-b)*Math.exp(-t/tau);
   return {series:[series("Corps 1",sample(6*tau,t=>eq+d/(c+d)*at(t))),series("Corps 2",sample(6*tau,t=>eq-c/(c+d)*at(t)))],metrics:[metric("Équilibre thermique",eq,"°C"),metric("Constante de temps",tau,"s"),metric("Chaleur échangée à l’équilibre",c*(a-eq),"J")]};
 }},
 chimie_reversible:{title:"Cinétique d’une réaction réversible",subject:"Chimie",formula:"A ⇌ B ; A′ = −k₁A + k₂B",note:"Réaction du premier ordre dans les deux sens, volume et température constants, solution idéale.",x:"Temps (s)",y:"Concentration (mol/L)",params:[p("A initial","mol/L",0,2,.1,1),p("B initial","mol/L",0,2,.1,0),p("Constante directe","s⁻¹",.05,1,.05,.3),p("Constante inverse","s⁻¹",.05,1,.05,.1)],run:([a,b,k,l])=>{
   const total=a+b,eq=l*total/(k+l),tau=1/(k+l),at=t=>eq+(a-eq)*Math.exp(-t/tau);
   return {series:[series("A",sample(6*tau,at)),series("B",sample(6*tau,t=>total-at(t)))],metrics:[metric("K (rapport B/A à l’équilibre)",k/l),metric("A à l’équilibre",eq,"mol/L"),metric("B à l’équilibre",total-eq,"mol/L")]};
 }},
 titrage_faible:{title:"Titrage acide faible / base forte",subject:"Chimie",formula:"[H⁺] + [Na⁺] = [OH⁻] + [A⁻]",note:"Acide monoprotique, solution idéale à 25 °C. Résolution du bilan de charge avec conservation de matière et Kw, sans approximation tampon.",x:"Volume de base (mL)",y:"pH",params:[p("Concentration acide","mol/L",.01,.2,.01,.1),p("Volume acide","mL",5,40,5,20),p("pKa","",3,7,.1,4.8),p("Concentration base","mol/L",.05,.2,.01,.1),p("Volume ajouté","mL",0,100,1,10)],run:([a,va,pka,b,vb])=>{
   const ka=10**(-pka),eq=a*va/b;
   const at=v=>{const ct=a*va/(va+v),na=b*v/(va+v);let lo=-1,hi=15;for(let i=0;i<65;i++){const mid=(lo+hi)/2,h=10**(-mid),res=h+na-1e-14/h-ct*ka/(ka+h);if(res>0)lo=mid;else hi=mid}return (lo+hi)/2};
   const pts=sample(Math.max(2*eq,vb,10),at);pts.push([eq,at(eq)]);pts.sort((a,b)=>a[0]-b[0]);
   return {series:[series("pH",pts)],markers:[[vb,at(vb)],[eq,at(eq)]],metrics:[metric("pH actuel",at(vb)),metric("Volume équivalent",eq,"mL"),metric("pH à l’équivalence",at(eq)),metric("pH à demi-équivalence",at(eq/2))]};
 }},
 arrhenius_compare:{title:"Température et vitesse de réaction",subject:"Chimie",formula:"k = A exp(−Ea/RT) ; C = C₀ exp(−kt)",note:"Réaction irréversible du premier ordre, deux températures constantes, même facteur préexponentiel et énergie d’activation.",x:"Temps (s)",y:"Concentration relative C/C₀",params:[p("Énergie d’activation","kJ/mol",20,80,5,50),p("log₁₀(A / s⁻¹)","",3,10,1,7),p("Température 1","K",280,400,5,300),p("Température 2","K",280,400,5,340)],run:([ea,A,t1,t2])=>{
   const k=t=>10**A*Math.exp(-ea*1000/(8.31446261815324*t)),a=k(t1),b=k(t2),end=5/Math.min(a,b);
   const times=[...new Set([...sample(end,t=>t).map(p=>p[0]),...sample(5/Math.max(a,b),t=>t).map(p=>p[0])])].sort((a,b)=>a-b);
   return {series:[series("Température 1",times.map(t=>[t,Math.exp(-a*t)])),series("Température 2",times.map(t=>[t,Math.exp(-b*t)]))],metrics:[metric("k à T1",a,"s⁻¹"),metric("k à T2",b,"s⁻¹"),metric("Rapport k2/k1",b/a),metric("Demi-vie T1",Math.log(2)/a,"s"),metric("Demi-vie T2",Math.log(2)/b,"s")]};
 }},
 derive_genetique:{title:"Dérive génétique de Wright-Fisher",subject:"SVT",formula:"Xₜ₊₁ ∼ Binomiale(2N, pₜ)",note:"Population diploïde finie, générations non chevauchantes, accouplement aléatoire, sans sélection, mutation ni migration. Quatre trajectoires fictives reproductibles.",x:"Générations",y:"Fréquence allélique A",params:[p("Population diploïde","",10,200,10,50),p("Fréquence initiale","",.1,.9,.05,.5),p("Générations","",20,200,10,100),p("Graine aléatoire","",1,1000,1,42)],run:([n,initial,gens,seed])=>{
   if(![n,gens,seed].every(Number.isInteger))throw Error("Effectifs, générations et graine entiers.");
   const curves=[];let fixed=0,lost=0;for(let j=0;j<4;j++){const rand=seedRandom(seed+j*7919),copies=2*n;let count=Math.round(initial*copies),points=[[0,count/copies]];for(let t=1;t<=gens;t++){let next=0;const f=count/copies;for(let i=0;i<copies;i++)if(rand()<f)next++;count=next;points.push([t,count/copies])}if(count===copies)fixed++;if(count===0)lost++;curves.push(series("Population "+(j+1),points))}
   return {series:curves,metrics:[metric("Fixations de A (sur 4)",fixed),metric("Pertes de A (sur 4)",lost),metric("Fréquence initiale réalisable",Math.round(initial*2*n)/(2*n))]};
 }},
 sir_sim:{title:"Épidémie SIR (modèle fictif)",subject:"SVT",formula:"S′ = −βSI/N ; I′ = βSI/N − γI ; R′ = γI",note:"Population fermée, mélange homogène, taux constants. Simulation pédagogique fictive, pas une prévision médicale.",x:"Temps (jours)",y:"Effectif",params:[p("Population","",1000,10000,1000,1000),p("Infectieux initiaux","",1,100,1,10),p("Transmission β","jour⁻¹",.05,.8,.05,.3),p("Retrait γ","jour⁻¹",.05,.5,.05,.1)],run:([n,i,b,c])=>{
   let y=[(n-i)/n,i/n,0],h=.05,max=i,peak=0,err=0;const pts=y.map(v=>[[0,v*n]]),f=([s,i,r])=>[-b*s*i,b*s*i-c*i,c*i];
   for(let j=1;j<=2000;j++){y=rk4(y,h,f);if(y.some(v=>v< -1e-10||!Number.isFinite(v)))throw Error("Intégration instable.");err=Math.max(err,Math.abs(y.reduce((a,b)=>a+b,0)-1));if(y[1]*n>max){max=y[1]*n;peak=j*h}if(j%5===0)y.forEach((v,k)=>pts[k].push([j*h,v*n]))}
   return {series:["Susceptibles","Infectieux","Retirés"].map((name,k)=>series(name,pts[k])),metrics:[metric("R₀ (modèle)",b/c),metric("Pic infectieux échantillonné",max),metric("Jour du pic",peak,"j"),metric("Écart relatif max. conservation",err)]};
 }},
 croissance_logistique:{title:"Croissance logistique et capacité limite",subject:"SVT",formula:"N(t) = K / (1 + (K/N₀−1) exp(−rt))",note:"Population continue, taux et capacité limite constants, sans structure d’âge ni variation environnementale.",x:"Temps (unités arbitraires)",y:"Effectif",params:[p("Population initiale","",10,200,10,50),p("Capacité limite","",100,1000,50,500),p("Taux de croissance","",.05,1,.05,.3)],run:([n,k,r])=>{
   const at=t=>k/(1+(k/n-1)*Math.exp(-r*t)),end=10/r;
   return {series:[series("Population",sample(end,at)),series("Capacité limite",sample(end,()=>k))],metrics:[metric("Population finale simulée",at(end)),metric("Capacité limite",k)]};
 }}
 };
 return {models};
})();
if(typeof module!=="undefined")module.exports=AdvancedLab;
