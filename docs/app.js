"use strict";
const $=id=>document.getElementById(id);
const subjects={
  maths:{name:"Mathématiques",description:"Calcul exact, algèbre, analyse, probabilités et matrices.",examples:["1/3+1/6","factor(x^2-5*x+6)","solve(x^2-5*x+6,x)","derivative(sin(x)*x,x)","integrate(x^2,x,0,3)","limit(sin(x)/x,x,0)","sum(k,k,1,100)","trinome(1,-5,6)","eqdiff(2,3,1)","binomiale(10,1/2,4)","det(matrix([[1,2],[3,4]]))","plot(sin(x),x,-6,6)"]},
  physique:{name:"Physique",description:"Mécanique, électricité, ondes et incertitudes. Valeurs en unités SI.",examples:["ohm(220,0.02)","cinetique(1200,20)","onde(440,343)","gravitation(5.972e24,7.348e22,384400000)","incertitude(0.03,0.04)","h*500e12","c/500e-9"]},
  chimie:{name:"Chimie",description:"Concentrations, pH idéal, masses molaires et réactions neutres.",examples:['masse("H2SO4")','masse("Ca(OH)2")','equilibre("C3H8+O2=CO2+H2O")',"dilution(0.2,10,100)","ph(1e-3)"]},
  svt:{name:"SVT",description:"Génétique des populations, croissance et microbiologie.",examples:["hardy(0.7)","croissance(100,0.2,5)","generation(100,8)","dilution_serie(1,1/10,3)","binomiale(4,1/4,2)"]}
};
subjects.maths.description="Calcul exact, algèbre, analyse, complexes, matrices, statistiques, équations différentielles et géométrie.";
subjects.maths.examples.push("produit_scalaire([1,2],[3,4])","produit_vectoriel([1,0,0],[0,1,0])","produit_mixte([1,0,0],[0,1,0],[0,0,1])","distance_points([0,0],[3,4])","angle_vecteurs([1,0],[1,1])","projection([2,3],[1,0])","droite_intersection([0,0],[1,1],[0,2],[1,-1])","plan_droite([0,0,0],[0,0,1],[0,0,2],[0,0,1])","plans_intersection([1,0,0],[1,0,0],[0,2,0],[0,1,0])","distance_plan([0,0,3],[0,0,1],[0,0,1])","distance_droite([0,3],[0,0],[1,0])","cercle([1,2],3)","sphere([0,0,0],2)",'conique("ellipse",[0,0],3,2)','conique("hyperbole",[0,0],2,1)','conique("parabole",[0,0],1,0)',"rotation2d([1,0],pi/2)","translation([1,2],[3,4])",'coordonnees([1,pi/2],"polaire","cartesien")','coordonnees([1,2,3],"cartesien","spherique")');
subjects.maths.examples.push("partielle(x^2*y,x)","gradient(x^2+y^2,[x,y])","jacobienne([x*y,x+y],[x,y])","hessienne(x^2+y^2,[x,y])","divergence([x,y,z],[x,y,z])","rotationnel([-y,x,0],[x,y,z])","integrale_multiple(x+y,[x,y],[[0,1],[0,1]])","integrale_multiple(1,[x,y,z],[[0,1],[0,2],[0,3]])","points_critiques(x^2-y^2,[x,y])","edo(y,t,y,0,1)","edo2(0,1,0,t,0,1,0)","euler_num(y,t,y,0,1,1,10)","rk4_num(y,t,y,0,1,1,100)","systeme_rk4([v,-y],t,[y,v],0,[1,0],10,200)","laplace(exp(-2*t),t,p)","inverse_laplace(1/p,p,t)","fourier(exp(-pi*x^2),x,k)","inverse_fourier(exp(-pi*k^2),k,x)");
subjects.maths.examples.push("descriptives([1,2,3,4,5])","quantile([1,2,3,4],1/4)","correlation([1,2,3],[2,4,6])","regression([1,2,3,4],[2,3,7,8])","regression([-2,-1,0,1,2],[4,1,0,1,4],2)","normale(1.96)","normale_intervalle(-1,1)","normale_quantile(0.975)","poisson(3,2)","binomiale_cdf(10,1/2,4)","exponentielle(2,1)","ic_moyenne([10,12,13,11,14])","ic_proportion(45,100)","test_student([10,12,13,11,14],10)","newton_num(x^2-2,x,1)","dichotomie(x^2-2,x,1,2)","integrale_num(sin(x),x,0,pi)");
subjects.maths.examples.push('inegalite(x^2,"<",4,x)',"domaine(sqrt(x-1),x)","domaine_fraction(x-1,x-1,x)","complexe(3+4*I)","racines_complexes(1,4)","division_poly(x^3+1,x+1,x)","fractions_partielles(1/(x*(x+1)),x)","poly_racines((x-1)^2*(x+2),x)","rang([[1,2],[2,4]])","echelon([[1,2],[3,4]])","valeurs_propres([[2,1],[1,2]])","diagonalisation([[2,1],[1,2]])","serie_infinie(1/2^k,k,1)","variations(x^2-4*x+3,1,x)","variations(x^2+1,x-1,x)");
subjects.maths.examples.push("implicite(x^2+y^2-4,x,y,-3,3,-3,3)","implicite(x^2-y^2-1,x,y,-4,4,-4,4)","implicite(y^2-x^3+x,x,y,-3,3,-3,3)","curves([sin(x),cos(x)],x,-6,6)","intersection(x^2,1,x,-2,2)","tangente(x^2,x,1,-2,2)","surface(sin(x)*cos(y),x,y,-3,3,-3,3)","suite_arith(2,3,4)","suite_geo(2,3,4)","stats([1,2,3])","taylor(exp(x),x,0,4)");
subjects.physique.description="Mécanique, solveur nodal DC/AC, électromagnétisme, fluides, thermodynamique, orbitales, relativité, quantique et incertitudes. Unités SI sauf indication.";
subjects.physique.examples.push('constante("G")','constante("k_B")','planete("Mars")','planete("Terre","gravite")');
subjects.physique.examples.push("circuit_noeuds(3,[[1,2,100],[2,0,100]],[[1,0,10]],[])","circuit_noeuds(2,[[1,0,2*I]],[[1,0,10]],[])","impedance_rlc(10,0.01,1e-6,1000)","puissance_ac(10+5*I,20)","coulomb(1e-6,-1e-6,0.1)","champ_electrique(1e-6,0.1)","force_lorentz(2,[1,0,0],[0,0,0],[0,0,3])","induction(100,0,0.01,0.1)","hydrostatique(1000,9.81,10,101325)","archimede(1000,0.01)","bernoulli(100000,1000,0,0,2,0)","reynolds(1000,1,0.01,0.001)","poiseuille(100,0.001,1,0.001)","carnot(600,300)","travail_isotherme(1,300,1,2)","vis_viva(5.972e24,7e6,7e6)","energie_relativiste(1,0.8*c)","puits_quantique(1,9.109e-31,1e-9)","propagation(x*y,[x,y],[2,3],[0.1,0.2])");
subjects.physique.examples.push('convertir(90,"km/h","m/s")','dimension("N*m")','convertir(20,"degC","K")',"newton(2,3)","mrua(0,0,2,3)","pesanteur(2,10)","ressort(100,0.2)","pendule(1,9.81)","orbite(5.972e24,7e6)",'resistances([100,200],"serie")','resistances([100,200],"parallele")',"joule(10,2,3)","rc(1000,1e-6,5,0.001)","rlc(10,0.01,1e-6,1000)","snell(1,1.5,30)","lentille(0.1,-0.2)","photon(500e12)","chaleur(2,4200,10)","rendement(80,100)","lorentz(0.8*c)","energie_repos(1)","de_broglie(1e-24)");
subjects.physique.examples.push("lancer(20,45)","gaz(1,300,1)","projectile(10,45)","radioactif(80,6,2)");
subjects.chimie.description="Chimie organique, structures moléculaires, thermodynamique, solubilité, titrages, équilibres et cinétique. Concentrations en mol/L sauf indication.";
subjects.chimie.examples.push('molecule("CCO")','molecule("CC(=O)O")','molecule("C1CCCCC1")','molecule("CC(=O)OCC")','molecule_nom("acétone")','insaturation("C6H6")','isomeres_formule("CCO","COC")',"solubilite(1e-10,[1,1])","solubilite_ion_commun(1e-10,[1,1],[0.1,0])","gibbs(10000,20,300)","constante_equilibre(-5000,298.15)","van_t_hoff(2,10000,298.15,320)","arrhenius(1e6,50000,298.15)","cinetique_ordre(0.1,0.2,100,2)");
subjects.chimie.examples.push('element("Fe")','composition("CuSO4·5H2O")','equilibre("Fe[2+]=Fe[3+]+e[-]")','equilibre("MnO4[-]+H[+]+e[-]=Mn[2+]+H2O")','avancement_chimie("H2+O2=H2O",[4,1,0])',"concentration(0.1,0.5)","beer_lambert(100,1,0.01)","conductivite([0.005,0.007],[10,10])","ph_acide(0.1,4.76)","ph_base(0.01)","tampon(4.76,0.1,0.1)","titrage(0.1,20,0.1,20)","titrage(0.1,20,0.1,20,4.76)","quotient([-1,1],[0.2,0.4],3)","nernst(0.77,1,0.1)","ordre1(0.1,0.02,50)");
subjects.chimie.examples.push("n_masse(18,18)","avancement([-2,-1,2],[4,1,0])");
subjects.svt.description="Bio-informatique, génétique, protéines, modèles de populations, géophysique et climat. Modèles pédagogiques avec hypothèses explicites.";
subjects.svt.examples.push('alignement("ACGT","AGT")','alignement("TTACGT","ACGTAA","local")','orf("ATGAAATAA")','proteine("MKLAV")','kmers("ACGTACGT",2)',"sir([990,10,0],0.3,0.1,100,300)","seir([990,0,10,0],0.3,0.2,0.1,100,300)","lotka_volterra([40,9],0.6,0.025,0.0125,0.4,10,100)","datation_fille(1,3,5730)","distance_sismique(6,3,10)","energie_sismique(6)","flux_geothermique(3,25)","climat_equilibre(1361,0.3)");
subjects.svt.examples.push('croisement("Aa","Aa")','croisement("AaBb","AaBb")','transcription("ATGC")','transcription("GCAT","matrice")','traduction("AUGGCUUAA")','mutations("ACGT","AGGT")',"alleles(25,50,25)","selection(0.5,1,0.9,0.7,30)","enzyme(10,2,2)","shannon([10,20,30])","simpson([5,5])","densite_population(100,20)","capture_recapture(9,9,4)","datation(1/4,5730)","tectonique(100,1000000)","gradient_geothermique(10,70,2)","profondeur_echo(1500,2)","debit_cardiaque(70,70)","ventilation(12,500)","potentiel_nernst(1,140,5)");
subjects.svt.examples.push('adn("ACGTGCTA")',"logistique(10,100,1,4)","radioactif(80,6,2)");
subjects.maths.examples.push("resoudre(2*x+3,7,x)","resoudre(x^2-5*x+6,0,x)","deriver_detail(sin(x)*x,x)","primitive_detail(3*x^2,x)","systeme_detail([[2,1],[1,-1]],[5,1])","verifier(x^2-4,2,x)","verifier(expand((x+1)^2),x^2+2*x+1)");
subjects.physique.examples.push('formule("ohm","I",[12,6])','formule("newton","m",[10,2])','formule("cinetique","v",[100,2])','formule("onde","lam",[343,440])');
subjects.chimie.examples.push('formule("concentration","C",[1,2])','formule("dilution","V1",[0.1,0.01,1])');
subjects.svt.examples.push('formule("debit_cardiaque","Q",[70,70])');
const frenchExamples={
  maths:["Calcule la dérivée de x² sin(x).","Résous 2x+3=7","Calcule l'intégrale de x^2 entre 0 et 3","Factorise x^2-5x+6","Trace sin(x) entre -3 et 3","Calcule 2,5 + 1,5"],
  physique:["Un objet de 2 kg se déplace à 36 km/h. Quelle est son énergie cinétique ?","Une voiture parcourt 150 km en 2 h. Quelle est sa vitesse moyenne en km/h ?","Calcule l’énergie électrique ; tension = 12 V ; résistance = 6 ohm ; durée = 2 min","Calcule le poids ; masse = 10 kg ; sur Mars","Quelle est la gravité sur Mars ?","Convertis 250 km/h en m/s","Convertis 20 °C en K","Convertis 1 bar en Pa"],
  chimie:["Calcule la concentration ; masse soluté = 18 g ; masse molaire = 18 g/mol ; volume = 500 mL","Calcule la concentration ; masse soluté = 18 g ; soluté = H2O ; volume = 1 L","Équilibre la réaction H2 + O2 = H2O","Calcule la masse molaire de H2O","Calcule le pH d'un acide fort de 0,001 mol/L"],
  svt:["Calcule le croisement génétique AaBb avec AaBb","Traduis ARN AUGGCUUAA","Analyse l'ADN ACGTGCTA","Trouve l'âge d'une roche dont il reste 25 % de l'isotope initial, demi-vie de 5730 ans"]
};
let worker,busy=false,ready=false,serial=0,pending=null,timer=null,bootTimer=null;
let history=[];try{const saved=JSON.parse(localStorage.getItem("scientifique-history")||"[]");if(Array.isArray(saved))history=saved.filter(e=>e&&typeof e.expression==="string"&&typeof e.text==="string").slice(0,40)}catch{}
const make=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el};
let activeSubject="maths";
function showSubject(key){
  activeSubject=key; $("exampleSearch").value=""; $("periodicPanel").hidden=key!=="chimie";
  const subject=subjects[key];
  $("subjectTitle").textContent=subject.name;$("description").textContent=subject.description;
  for(const button of $("subjects").children)button.setAttribute("aria-pressed",String(button.dataset.key===key));
  renderExamples();
}
const symbols="H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split(" ");
const periods=[
  ["H",...Array(16).fill(""),"He"],
  ["Li","Be",...Array(10).fill(""),"B","C","N","O","F","Ne"],
  ["Na","Mg",...Array(10).fill(""),"Al","Si","P","S","Cl","Ar"],
  symbols.slice(18,36),symbols.slice(36,54),
  ["Cs","Ba","*La",...symbols.slice(71,86)],
  ["Fr","Ra","*Ac",...symbols.slice(103,118)],
  ["","",...symbols.slice(56,71),""],
  ["","",...symbols.slice(88,103),""]
];
for(const [row,period] of periods.entries()){
  for(const [col,symbol] of period.entries()){
    if(!symbol)continue;
    const button=make("button",symbol);button.type="button";button.style.gridRow=String(row+1);button.style.gridColumn=String(col+1);
    if(symbol.startsWith("*")){button.disabled=true;button.textContent=symbol==="*La"?"57–71":"89–103"}
    else {button.prepend(make("small",String(symbols.indexOf(symbol)+1)));button.setAttribute("aria-label",symbol+" numéro atomique "+(symbols.indexOf(symbol)+1));button.onclick=()=>{$("inputMode").value="commande";$("inputMode").dispatchEvent(new Event("change"));$("expression").value='element("'+symbol+'")';$("expression").focus()}}
    $("periodicTable").append(button);
  }
}
function renderExamples(){
  const query=$("exampleSearch").value.toLowerCase().trim();
  const mode=$("inputMode").value;
  const examples=mode==="francais"?frenchExamples[activeSubject]:mode==="commande"?subjects[activeSubject].examples:[...frenchExamples[activeSubject],...subjects[activeSubject].examples];
  const normalize=v=>v.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
  const filtered=examples.filter(example=>normalize(example).includes(normalize(query)));
  $("examples").replaceChildren(...filtered.map(example=>{const b=make("button",example);b.type="button";b.onclick=()=>{$("expression").value=example;$("expression").focus()};return b}));
}
$("exampleSearch").addEventListener("input",renderExamples);
$("inputMode").addEventListener("change",()=>{const mode=$("inputMode").value;$("expression").placeholder=mode==="commande"?"derivative(x^3,x)":"Calcule la dérivée de x² sin(x)";renderExamples()});
for(const [key,subject] of Object.entries(subjects)){const b=make("button",subject.name);b.dataset.key=key;b.onclick=()=>showSubject(key);$("subjects").append(b)}
function insertMathTemplate(value,start,end,before,after="",limit=500){
  const selected=value.slice(start,end),inserted=before+selected+after;
  if(value.length-(end-start)+inserted.length>limit)return null;
  const cursor=start+before.length+selected.length;
  return {value:value.slice(0,start)+inserted+value.slice(end),cursor};
}
function insertMathKey(before,after=""){
  const input=$("expression"),next=insertMathTemplate(input.value,input.selectionStart,input.selectionEnd,before,after,input.maxLength);
  if(!next){$("keyStatus").textContent="Expression limitée à "+input.maxLength+" caractères.";return;}
  input.value=next.value;input.focus();input.setSelectionRange(next.cursor,next.cursor);$("keyStatus").textContent="";
}
for(const token of ["7","8","9","/","4","5","6","*","1","2","3","-","0",".","^","+","(",")","x",",","pi","sqrt(","sin(","cos("]){
  const b=make("button",token);b.type="button";b.onclick=()=>{const input=$("expression"),start=input.selectionStart,end=input.selectionEnd;if(input.value.length-(end-start)+token.length>input.maxLength){$("keyStatus").textContent="Expression trop longue.";return;}input.setRangeText(token,start,end,"end");input.focus();$("keyStatus").textContent=""};$("keys").append(b)
}
const mathTemplates=[
 ["Fraction","(",")/()"],["Puissance","(",")^()"],["Racine","sqrt(",")"],["Valeur absolue","abs(",")"],
 ["Logarithme","log(",")"],["Exponentielle","exp(",")"],["Tangente","tan(",")"],
 ["Dérivée","derivative(",",x)"],["Intégrale","integrate(",",x)"],["Équation","solve(",",x)"],
 ["Somme","sum(",",k,1,10)"],["Parenthèses","(",")"]
];
for(const [label,before,after] of mathTemplates){const button=make("button",label);button.type="button";button.onclick=()=>insertMathKey(before,after);$("mathTemplates").append(button);}
$("expression").addEventListener("input",()=>$("keyStatus").textContent="");
function matrixCommand(cells,operation){
  if(!Array.isArray(cells)||cells.length<1||cells.length>6||!Array.isArray(cells[0])||cells[0].length<1||cells[0].length>6||cells.some(row=>!Array.isArray(row)||row.length!==cells[0].length))throw Error("Dimensions de matrice invalides.");
  const operations=["matrix","det","inverse","rang","echelon"];
  if(!operations.includes(operation))throw Error("Opération inconnue.");
  if(["det","inverse"].includes(operation)&&cells.length!==cells[0].length)throw Error("Une matrice carrée est nécessaire.");
  const rows=cells.map(row=>row.map(raw=>{
    const v=String(raw).trim().replace(",",".");
    if(v.length>24||!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\/[+-]?\d+)?$/.test(v)||(/\/[+-]?0+$/.test(v)))throw Error("Chaque cellule doit contenir un nombre ou une fraction non nulle au dénominateur.");
    return v;
  }));
  const array="["+rows.map(r=>"["+r.join(",")+"]").join(",")+"]";
  const command=["det","inverse"].includes(operation)?operation+"(matrix("+array+"))":operation+"("+array+")";
  if(command.length>500)throw Error("Commande trop longue (500 caractères maximum).");
  return command;
}
function renderMatrixEditor(){
  const grid=$("matrixCells"),r=Number($("matrixRows").value),c=Number($("matrixCols").value),old=new Map([...grid.querySelectorAll("input")].map(x=>[x.name,x.value]));
  grid.replaceChildren();grid.style.gridTemplateColumns="repeat("+c+",minmax(0,1fr))";
  for(let i=0;i<r;i++)for(let j=0;j<c;j++){const input=document.createElement("input");input.type="text";input.name=i+":"+j;input.value=old.get(input.name)??"0";input.maxLength=24;input.setAttribute("aria-label","Ligne "+(i+1)+", colonne "+(j+1));input.style.minWidth="0";input.style.width="100%";grid.append(input);}
}
$("matrixRows").addEventListener("change",renderMatrixEditor);
$("matrixCols").addEventListener("change",renderMatrixEditor);
$("matrixInsert").onclick=()=>{
  try{
    const r=Number($("matrixRows").value),c=Number($("matrixCols").value),inputs=[...$("matrixCells").querySelectorAll("input")];
    const command=matrixCommand(Array.from({length:r},(_,i)=>inputs.slice(i*c,(i+1)*c).map(x=>x.value)),$("matrixOperation").value);
    const input=$("expression");if(input.value.trim()&&input.value!==command&&!confirm("Remplacer l’expression actuelle par cette matrice ?"))return;
    $("inputMode").value="commande";$("inputMode").dispatchEvent(new Event("change"));input.value=command;input.focus();$("matrixStatus").textContent="Commande insérée.";
  }catch(error){$("matrixStatus").textContent=error.message;}
};
renderMatrixEditor();

function geometryCommand(operation,values){
 const definitions={distance_points:4,cercle:3,projection:4,translation:4,rotation2d:3};
 if(!Object.hasOwn(definitions,operation)||values.length!==definitions[operation])throw Error("Construction inconnue.");
 const v=values.map(raw=>{const x=String(raw).trim().replace(",",".");if(!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)$/.test(x)||!Number.isFinite(Number(x))||Math.abs(Number(x))>1000000)throw Error("Coordonnées numériques entre −1 000 000 et 1 000 000 attendues.");return String(Number(x));});
 const a="["+v[0]+","+v[1]+"]",b="["+v[2]+","+v[3]+"]";
 if(operation==="cercle"){if(Number(v[2])<=0)throw Error("Le rayon doit être strictement positif.");return "cercle("+a+","+v[2]+")";}
 if(operation==="rotation2d")return "rotation2d("+a+","+v[2]+"*pi/180)";
 if(operation==="projection"&&Number(v[2])===0&&Number(v[3])===0)throw Error("La direction ne doit pas être nulle.");
 return operation+"("+a+","+b+")";
}
const geometryFields={distance_points:["A : x","A : y","B : x","B : y"],cercle:["Centre : x","Centre : y","Rayon"],projection:["Vecteur u : x","Vecteur u : y","Direction v : x","Direction v : y"],translation:["Point : x","Point : y","Déplacement : x","Déplacement : y"],rotation2d:["Point : x","Point : y","Angle (degrés)"]};
function renderGeometryEditor(){
 const area=$("geometryFields"),operation=$("geometryOperation").value;area.replaceChildren();$("geometryStatus").textContent="";
 const defaults=operation==="cercle"?[0,0,2]:operation==="rotation2d"?[2,0,90]:[0,0,3,4];
 for(const [i,name] of geometryFields[operation].entries()){const label=make("label",name),input=document.createElement("input");input.type="text";input.inputMode="decimal";input.maxLength=20;input.value=String(defaults[i]);label.append(input);area.append(label);}
}
$("geometryOperation").addEventListener("change",renderGeometryEditor);
$("geometryInsert").onclick=()=>{
 try{const command=geometryCommand($("geometryOperation").value,[...$("geometryFields").querySelectorAll("input")].map(x=>x.value));
 const input=$("expression");if(input.value.trim()&&input.value!==command&&!confirm("Remplacer l’expression actuelle par cette construction ?"))return;
 $("inputMode").value="commande";$("inputMode").dispatchEvent(new Event("change"));input.value=command;input.focus();$("geometryStatus").textContent="Construction insérée. Clique sur Calculer pour afficher le résultat et le graphique.";
 }catch(error){$("geometryStatus").textContent=error.message;}
};
renderGeometryEditor();

function updateButtons(){$("submit").disabled=!ready||busy;$("cancel").disabled=!busy;$("retryEngine").hidden=ready||busy}
function start(){
  clearTimeout(timer);clearTimeout(bootTimer);worker?.terminate();pending=null;ready=false;busy=false;updateButtons();$("retryEngine").hidden=true;$("status").textContent="Chargement de SymPy…";
  let current;try{current=new Worker("worker.js")}catch(error){engineFailure(String(error));return}worker=current;
  bootTimer=setTimeout(()=>{if(current===worker)engineFailure("Chargement trop long. Vérifie la connexion puis réessaie.")},120000);
  current.onmessage=({data})=>{
    if(current!==worker)return;
    if(data.type==="ready"){clearTimeout(bootTimer);ready=true;$("status").textContent="Moteur prêt · "+data.count+" contrôles rapides";updateButtons()}
    if(data.type==="fatal"){engineFailure(data.error)}
    if(data.type==="result"&&data.id===pending?.id){clearTimeout(timer);const {expression,mode}=pending;pending=null;busy=false;updateButtons();display(data.result,expression,mode)}
  };
  current.onerror=event=>{if(current!==worker)return;engineFailure(event.message)};
}
function engineFailure(message){clearTimeout(timer);clearTimeout(bootTimer);worker?.terminate();worker=null;pending=null;ready=false;busy=false;$("status").textContent="Moteur indisponible";showError(message);updateButtons()}
$("retryEngine").onclick=start;
function showError(message){showInterpretation(null);const p=make("p",message||"Calcul impossible.");p.className="error";$("result").replaceChildren(p);$("steps").replaceChildren();Graph.clear()}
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
function display(result,expression,mode){
  if(result.error){showError(result.error);return}
  showInterpretation(result.interpreted);
  if($("learningMode").checked){
    Graph.clear();
    $("result").replaceChildren(make("p","Solution masquée. Essaie de résoudre le problème avant de consulter la correction."));
    $("steps").replaceChildren();
    const hints=result.hints||["Identifier les données, la grandeur recherchée et les unités ou règles de calcul.","Écrire la relation adaptée, effectuer le calcul et contrôler la cohérence du résultat."];
    const list=make("ol","");$("steps").append(make("h3","Indices progressifs"),list);
    const hintButton=make("button","Indice suivant"),reveal=make("button","Afficher la correction");
    hintButton.type=reveal.type="button";hintButton.className="secondary";
    let next=0;hintButton.disabled=hints.length===0;
    hintButton.onclick=()=>{if(next<hints.length)list.append(make("li",hints[next++]));hintButton.disabled=next>=hints.length};
    reveal.onclick=()=>renderSolution(result,expression,mode);
    const controls=make("div","");controls.className="actions";controls.append(hintButton,reveal);$("steps").append(controls);
    return;
  }
  renderSolution(result,expression,mode);
}
function showInterpretation(command){const el=$("interpreted");el.hidden=!command;el.textContent=command?"Commande interprétée : "+command:""}
function renderSolution(result,expression,mode){
  const math=mathNode(result.mathml);
  if(math && math.textContent.trim()){
    const area=make("div","");area.className="math-result";area.append(math);
    if(result.unit)area.append(make("span",result.unit));
    $("result").replaceChildren(area);
    const details=make("details","");details.append(make("summary","Texte et LaTeX"),make("pre",result.text),make("pre",result.latex||""));$("result").append(details);
  }else $("result").replaceChildren(make("pre",result.pretty+(result.unit?" "+result.unit:"")));
  $("steps").replaceChildren();
  if(result.steps?.length){const list=make("ol","");for(const step of result.steps)list.append(make("li",step));$("steps").append(make("h3","Méthode"),list)}
  if(result.checks?.length){
    const checks=make("ul","");for(const check of result.checks)checks.append(make("li",check));$("steps").append(make("h3","Contrôle du résultat"),checks);
  }
  const exportButton=make("button","Exporter la correction (.txt)");exportButton.type="button";exportButton.className="secondary";
  exportButton.onclick=()=>{
    const report=["Exercice : "+expression,...(result.interpreted?["Commande : "+result.interpreted]:[]),...(result.steps||[]).map((step,i)=>(i+1)+". "+step),"Résultat : "+result.text+(result.unit?" "+result.unit:""),...(result.checks||[]).map(check=>"Contrôle : "+check)].join("\n\n");
    const url=URL.createObjectURL(new Blob([report],{type:"text/plain;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="correction.txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };$("steps").append(exportButton);
  for(const [label,tableData] of [["",result.table],["Échiquier de croisement",result.punnett]]){
    if(!tableData || !Array.isArray(tableData.headers) || !Array.isArray(tableData.rows))continue;
    if(label)$("result").append(make("h3",label));
    const wrap=make("div","");wrap.className="result-table";const table=make("table",""),head=make("thead",""),tr=make("tr","");
    for(const header of tableData.headers){const th=make("th",header);th.scope="col";tr.append(th)}head.append(tr);table.append(head);
    const body=make("tbody","");for(const row of tableData.rows){const r=make("tr","");for(const value of row)r.append(make("td",String(value)));body.append(r)}table.append(body);wrap.append(table);$("result").append(wrap);
  }
  if(Array.isArray(result.alignment)&&result.alignment.length===3){const panel=make("div","");panel.className="alignment-panel";panel.append(make("h3","Alignement des séquences"));const pre=make("pre",result.alignment.join("\n"));panel.append(pre);$("result").append(panel)}
  if(result.molecule){const panel=make("div","");panel.className="molecule-panel";panel.append(make("h3","Connectivité moléculaire (2D)"));try{panel.append(MoleculeView.draw(result.molecule));panel.append(make("p","Schéma topologique : ni angles physiques, ni stéréochimie."))}catch(error){panel.append(make("p","Schéma indisponible : "+error.message))}$("result").append(panel)}
  Graph.set(result);
  history.unshift({expression,mode,text:String(result.text).slice(0,500)});history=history.slice(0,40);save();
}
function save(){try{localStorage.setItem("scientifique-history",JSON.stringify(history))}catch{}renderHistory()}
function renderHistory(){$("exportHistory").disabled=!history.length;$("history").replaceChildren(...history.map(entry=>{const b=make("button",entry.expression+" → "+entry.text);b.className="entry";b.onclick=()=>{$("inputMode").value=["auto","francais","commande"].includes(entry.mode)?entry.mode:"auto";$("inputMode").dispatchEvent(new Event("change"));$("expression").value=entry.expression;$("expression").focus()};return b}));if(!history.length)$("history").append(make("p","Aucun calcul enregistré."))}
$("exportHistory").onclick=()=>{
  if(!history.length)return;
  const report=history.map((entry,i)=>[String(i+1)+". "+entry.expression,"Mode : "+(["auto","francais","commande"].includes(entry.mode)?entry.mode:"auto"),"Résultat : "+entry.text].join("\n")).join("\n\n");
  const url=URL.createObjectURL(new Blob([report],{type:"text/plain;charset=utf-8"}));
  const a=document.createElement("a");a.href=url;a.download="historique-scientifique.txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
$("clear").onclick=()=>{if(history.length&&confirm("Effacer tout l’historique local ?")){history=[];save()}};
$("form").onsubmit=event=>{event.preventDefault();if(!ready||busy)return;const expression=$("expression").value.trim();if(!expression)return;busy=true;pending={id:++serial,expression,mode:$("inputMode").value};showInterpretation(null);$("result").replaceChildren(make("p","Calcul en cours…"));$("steps").replaceChildren();Graph.clear();updateButtons();worker.postMessage(pending);timer=setTimeout(()=>{if(busy){showError("Calcul interrompu après 45 secondes. Essaie une expression plus simple.");start()}},45000)};
$("expression").onkeydown=e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();$("form").requestSubmit()}};
$("cancel").onclick=()=>{worker.terminate();pending=null;showError("Calcul annulé.");start()};
$("problemExample").onchange=()=>{const v=$("problemExample").value;if(!v)return;$("inputMode").value="francais";$("inputMode").dispatchEvent(new Event("change"));$("expression").value=v;$("expression").focus();$("problemExample").value=""};
subjects.maths.examples.push('equation_rationnelle("(x^2-1)/(x-1)","2",x)','inequation_rationnelle("1/x",">","0",x)',"systeme_lineaire([x+y-3,x-y-1],[x,y])","systeme_quadratique([x^2+y^2-5,x-y-1],[x,y])");
subjects.chimie.examples.push('reaction_masses("H2+O2=H2O",[4.032,31.998,0])');
frenchExamples.physique.push("Calcule intensité | puissance | énergie électrique ; tension = 12 V ; resistance = 6 ohm ; durée = 2 min","Calcule pression ; force = 100 N ; surface = 2 m^2");
frenchExamples.chimie.push("Calcule concentration finale ; concentration initiale = 2 mol/L ; volume initial = 10 mL ; volume final = 100 mL");
frenchExamples.svt.push("Calcule âge isotopique en an ; fraction restante = 25 % ; demi-vie = 5730 an");
showSubject("maths");renderHistory();
const referenceCommand=new URLSearchParams(location.search).get("commande");
if(referenceCommand&&referenceCommand.length<=500){$("inputMode").value="commande";$("inputMode").dispatchEvent(new Event("change"));$("expression").value=referenceCommand}
start();
