"""Moteur scientifique : expressions autorisées, sans eval de la saisie."""
import ast
import json
import re
import operator
from html.entities import html5
import sympy as s

def result(value, steps=(), unit=""):
    renderable = isinstance(value, (s.Basic, s.MatrixBase, list, tuple, dict))
    try:
        math_value = s.Tuple(*value) if isinstance(value,(list,tuple)) and all(isinstance(item,s.Basic) for item in value) else value
        markup = s.printing.mathml(math_value, printer="presentation") if renderable else ""
        # SymPy utilise des entités HTML comme &pi; non définies en XML.
        def numeric_entity(match):
            name=match.group(1)
            chars=html5.get(name+";")
            return "".join(f"&#{ord(char)};" for char in chars) if chars else match.group(0)
        markup=re.sub(r"&([A-Za-z][A-Za-z0-9]+);",numeric_entity,markup)
    except (TypeError, ValueError, NotImplementedError, AttributeError):
        markup = ""
    return {"text": str(value), "pretty": s.pretty(value) if renderable else str(value),
            "latex": s.latex(value) if renderable else "", "mathml": markup, "steps": list(steps), "unit": unit}

def positive(x, name):
    if x.is_real is not True or x.is_positive is not True:
        raise ValueError(f"{name} doit être strictement positif.")
    return x

def probability(x):
    if x.is_real is not True or not 0 <= x <= 1:
        raise ValueError("Probabilité comprise entre 0 et 1.")
    return x

def trinome(a,b,c):
    if a == 0:
        raise ValueError("a doit être non nul.")
    d = b*b-4*a*c
    roots = s.solve(a*s.Symbol("x")**2+b*s.Symbol("x")+c,s.Symbol("x"))
    return result(roots, [f"Discriminant : Δ = b² − 4ac = {d}",
        "Solutions : x = (−b ± √Δ)/(2a).", "Les racines complexes sont incluses si nécessaire."])

def binomiale(n,p,k):
    probability(p)
    if n.is_Integer is not True or k.is_Integer is not True or not 0 <= k <= n <= 10000:
        raise ValueError("Il faut des entiers 0 ≤ k ≤ n ≤ 10 000.")
    return result(s.binomial(n,k)*p**k*(1-p)**(n-k),
        ["P(X = k) = C(n,k) × p^k × (1−p)^(n−k).", f"Coefficient binomial : {s.binomial(n,k)}"])

def eqdiff(a,b,y0):
    x=s.Symbol("x")
    y=y0+b*x if a==0 else (y0+b/a)*s.exp(a*x)-b/a
    return result(s.simplify(y), ["Équation : y′ = ay + b, y(0) = y₀.",
        "Si a = 0 : y = y₀ + bx. Sinon : y = (y₀+b/a)e^(ax)−b/a."])

def ohm(r,i):
    positive(r,"R")
    return result(r*i, ["U = R × I.", f"U = {r} × {i}"], "V")

def cinetique(m,v):
    positive(m,"masse")
    return result(m*v*v/2, ["Ec = ½mv² (m en kg, v en m/s)."], "J")

def onde(f,v):
    return result(positive(v,"vitesse")/positive(f,"fréquence"), ["λ = v/f."], "m")

def gravitation(m1,m2,r):
    return result(s.Rational("6.67430e-11")*positive(m1,"m₁")*positive(m2,"m₂")/positive(r,"distance")**2,
        ["F = Gm₁m₂/r², G ≈ 6,67430 × 10⁻¹¹ SI."], "N")

def dilution(c1,v1,v2):
    return result(positive(c1,"C₁")*positive(v1,"V₁")/positive(v2,"V₂"),
        ["C₁V₁ = C₂V₂ ; mêmes unités de volume."], "mol/L")

def ph(c):
    return result(s.N(-s.log(positive(c,"[H₃O⁺]"),10),12),
        ["pH = −log₁₀([H₃O⁺]/c°), approximation idéale.", "Concentration en mol/L."])

def incertitude(a,b):
    if a.is_nonnegative is not True or b.is_nonnegative is not True:
        raise ValueError("Les incertitudes doivent être positives ou nulles.")
    return result(s.sqrt(a*a+b*b), ["u(A ± B) = √(u(A)² + u(B)²), si indépendantes."])

MASSES = { "H":"1.008","He":"4.0026","Li":"6.94","B":"10.81","C":"12.011",
    "N":"14.007","O":"15.999","F":"18.998","Ne":"20.180","Na":"22.990",
    "Mg":"24.305","Al":"26.982","Si":"28.085","P":"30.974","S":"32.06",
    "Cl":"35.45","Ar":"39.948","K":"39.0983","Ca":"40.078","Cr":"51.996",
    "Mn":"54.938","Fe":"55.845","Co":"58.933","Ni":"58.693","Cu":"63.546",
    "Zn":"65.38","Br":"79.904","Ag":"107.8682","I":"126.90447","Ba":"137.327",
    "Pb":"207.2","U":"238.02891" }

def atoms(formula):
    if not isinstance(formula,str) or not formula or len(formula)>100:
        raise ValueError("Formule chimique entre guillemets, ex. \"Ca(OH)2\".")
    tokens=re.findall(r"[A-Z][a-z]?|[0-9]+|[()]",formula)
    if "".join(tokens)!=formula:
        raise ValueError("Formule non reconnue (ions et hydrates non pris en charge).")
    stack=[{}]
    i=0
    while i<len(tokens):
        t=tokens[i]; i+=1
        if t=="(":
            stack.append({}); continue
        if t==")":
            if len(stack)==1 or not stack[-1]: raise ValueError("Parenthèses invalides.")
            group=stack.pop()
        elif re.fullmatch(r"[A-Z][a-z]?",t):
            if t not in MASSES: raise ValueError(f"Élément non pris en charge : {t}")
            group={t:1}
        else: raise ValueError("Indice inattendu.")
        n=1
        if i<len(tokens) and tokens[i].isdigit():
            n=int(tokens[i]); i+=1
            if not 1<=n<=1000: raise ValueError("Indice hors limites.")
        for e,q in group.items(): stack[-1][e]=stack[-1].get(e,0)+q*n
    if len(stack)!=1 or not stack[0]: raise ValueError("Formule incomplète.")
    return stack[0]

def masse(formula):
    composition=atoms(formula)
    terms=[s.Rational(MASSES[e])*n for e,n in composition.items()]
    return result(s.N(sum(terms),10), [f"{e} : {n} × {MASSES[e]}" for e,n in composition.items()], "g/mol")

def equilibre(equation):
    if not isinstance(equation,str) or len(equation)>220 or equation.count("=")!=1:
        raise ValueError("Exemple : equilibre(\"C3H8+O2=CO2+H2O\").")
    left,right=([f.strip() for f in side.split("+")] for side in equation.split("="))
    formulas=left+right
    if len(formulas)>12: raise ValueError("Trop d'espèces.")
    counts=[atoms(f) for f in formulas]
    elements=sorted(set().union(*counts))
    matrix=s.Matrix([[c.get(e,0)*(1 if j<len(left) else -1) for j,c in enumerate(counts)] for e in elements])
    basis=matrix.nullspace()
    if len(basis)!=1: raise ValueError("Pas de solution unique à un facteur près.")
    v=basis[0]; scale=s.ilcm(*[x.q for x in v]); coefficients=[int(x*scale) for x in v]
    if all(x<0 for x in coefficients): coefficients=[-x for x in coefficients]
    if any(x<=0 for x in coefficients): raise ValueError("Pas d'équilibrage positif pour ces espèces.")
    labels=[(str(c)+" " if c!=1 else "")+f for c,f in zip(coefficients,formulas)]
    return result(" + ".join(labels[:len(left)])+" → "+" + ".join(labels[len(left):]),
        ["Conservation de chaque élément : "+", ".join(elements), "Résolution du système linéaire stœchiométrique.", "Coefficients entiers minimaux : "+str(coefficients)])

def hardy(p):
    probability(p); q=1-p
    return result(f"AA : {p*p} ; Aa : {2*p*q} ; aa : {q*q}",
        ["Équilibre de Hardy-Weinberg : p + q = 1.", "Fréquences génotypiques : p², 2pq, q².", "Hypothèses : panmixie, pas de sélection, migration, mutation ou dérive significative."])

def croissance(n0,r,t):
    positive(n0,"N₀")
    return result(n0*s.exp(r*t), ["Modèle exponentiel : N(t) = N₀e^(rt).", "r et t doivent avoir des unités compatibles ; ressources non limitantes."])

def generation(n0,n):
    positive(n0,"N₀")
    if n.is_Integer is not True or not 0<=n<=10000: raise ValueError("Nombre de générations entier positif ou nul (max. 10000).")
    return result(n0*2**n, ["Division binaire idéale : N = N₀ × 2^n."])

def dilution_serie(c,d,n):
    positive(c,"concentration")
    if not 0<d<=1 or n.is_Integer is not True or not 0<=n<=10000: raise ValueError("Facteur restant 0 < d ≤ 1, n entier positif ou nul.")
    return result(c*d**n, ["Cₙ = C₀ × d^n (d = fraction conservée à chaque dilution)."])

def solve(expr,var):
    return s.solve(expr,var)

def integrate(*args):
    return s.integrate(args[0],args[1] if len(args)==2 else tuple(args[1:]))

def summation(f,k,a,b):
    return s.summation(f,(k,a,b))

def product(f,k,a,b):
    return s.product(f,(k,a,b))

def plot(expr,var,a,b):
    if not isinstance(var,s.Symbol) or expr.free_symbols-{var}: raise ValueError("Une seule variable libre.")
    lo,hi=float(a),float(b)
    if not -1e8<=lo<hi<=1e8: raise ValueError("Intervalle invalide.")
    points=[]
    for i in range(401):
        x=lo+(hi-lo)*i/400
        try:
            y=float(expr.subs(var,x).evalf())
            if not -1e12<y<1e12: y=None
        except (ValueError,TypeError,OverflowError): y=None
        points.append([x,y])
    return {"text":str(expr), "pretty":s.pretty(expr), "latex":s.latex(expr), "steps":["Tracé numérique de 401 points : une discontinuité peut nécessiter un zoom."], "unit":"", "points":points}

def suite_arith(u0,r,n):
    if n.is_Integer is not True or not 0<=n<=10000: raise ValueError("n entier de 0 à 10000.")
    return result(u0+n*r, ["uₙ = u₀ + nr."])

def suite_geo(u0,q,n):
    if n.is_Integer is not True or not 0<=n<=10000: raise ValueError("n entier de 0 à 10000.")
    return result(u0*q**n, ["uₙ = u₀ × qⁿ."])

def stats(values):
    if not isinstance(values,list) or not values or len(values)>100 or any(getattr(x,"is_real",False) is not True for x in values):
        raise ValueError("Liste de 1 à 100 nombres réels.")
    n=len(values); mean=sum(values)/n
    variance=sum((x-mean)**2 for x in values)/n
    ordered=sorted(values)
    median=(ordered[(n-1)//2]+ordered[n//2])/2
    return result(f"n = {n} ; moyenne = {mean} ; médiane = {median} ; variance = {variance} ; écart-type = {s.sqrt(variance)}",
        ["Moyenne = somme / n.", "Variance descriptive = somme des écarts au carré / n.", "Écart-type = racine de la variance."])

def taylor(f,x,a,n):
    if n.is_Integer is not True or not 0<=n<=12: raise ValueError("Ordre de 0 à 12.")
    return result(s.series(f,x,a,int(n)+1), ["Développement limité autour du point indiqué."])

def gaz(n,t,v):
    return result(s.N(positive(n,"n")*s.Rational("8.31446261815324")*positive(t,"T")/positive(v,"V"),10),
        ["Gaz parfait : PV = nRT ; T en K, V en m³, n en mol."],"Pa")

def projectile(v,angle):
    positive(v,"vitesse")
    if angle.is_real is not True or not 0<angle<90: raise ValueError("Angle en degrés entre 0 et 90.")
    g=s.Rational("9.80665"); theta=angle*s.pi/180
    return result(s.simplify(v*v*s.sin(2*theta)/g),
        ["Portée = v₀² sin(2θ)/g.", "Sol horizontal, même altitude au départ et à l'arrivée, sans frottements."],"m")

def radioactif(n0,t,demi):
    positive(n0,"N₀"); positive(demi,"demi-vie")
    if t.is_nonnegative is not True: raise ValueError("Temps positif ou nul.")
    return result(n0*2**(-t/demi), ["N(t) = N₀ × 2^(−t/t½).", "Temps et demi-vie dans la même unité."])

def n_masse(m,molaire):
    return result(positive(m,"m")/positive(molaire,"M"), ["n = m/M ; m en g, M en g/mol."],"mol")

def avancement(coefficients,initial):
    if not isinstance(coefficients,list) or not isinstance(initial,list) or len(coefficients)!=len(initial) or not 2<=len(initial)<=12:
        raise ValueError("Deux listes de même taille (2 à 12 espèces).")
    if any(getattr(x,"is_Integer",False) is not True or x==0 for x in coefficients) or not any(x>0 for x in coefficients) or not any(x<0 for x in coefficients):
        raise ValueError("Coefficients entiers non nuls : négatifs pour réactifs, positifs pour produits.")
    if any(getattr(x,"is_nonnegative",False) is not True for x in initial): raise ValueError("Quantités initiales positives ou nulles.")
    maximum=min(n/(-a) for a,n in zip(coefficients,initial) if a<0)
    final=[n+a*maximum for a,n in zip(coefficients,initial)]
    limiting=[str(i+1) for i,(a,n) in enumerate(zip(coefficients,final)) if a<0 and n==0]
    return result(f"ξmax = {maximum} mol ; réactifs limitants : {', '.join(limiting)}",
        ["Réaction supposée totale ; coefficients fournis par l'utilisateur.", "nᵢ(ξ) = nᵢ,₀ + νᵢξ.", "ξmax = min(nᵢ,₀/|νᵢ|) pour les réactifs.", "Quantités finales (mol) : "+str(final)])

def adn(sequence):
    if not isinstance(sequence,str): raise ValueError("Séquence entre guillemets.")
    seq="".join(sequence.upper().split())
    if not seq or len(seq)>400 or set(seq)-set("ACGT"): raise ValueError("ADN : uniquement A, C, G, T (400 bases max.).")
    comp=seq.translate(str.maketrans("ACGT","TGCA"))
    gc=s.Rational(100*(seq.count("G")+seq.count("C")),len(seq))
    return result(f"{len(seq)} bases ; GC = {float(gc):.2f} %",
        ["Brin saisi 5′→3′ : "+seq,"Complément inverse 5′→3′ : "+comp[::-1],"ARN correspondant au brin codant : "+seq.replace("T","U")])

def logistique(n0,k,r,t):
    positive(n0,"N₀"); positive(k,"K")
    if n0>k: raise ValueError("Dans ce modèle, N₀ ≤ K.")
    return result(k/(1+(k/n0-1)*s.exp(-r*t)), ["N(t) = K/[1+(K/N₀−1)e^(−rt)]."])

def graph_bounds(a,b):
    lo,hi=float(a),float(b)
    if not -1e8<=lo<hi<=1e8: raise ValueError("Intervalle invalide.")
    return lo,hi

def real_sample(expr, values):
    try:
        v=float(expr.subs(values, simultaneous=True).evalf())
        return v if -1e12<v<1e12 else None
    except (ValueError,TypeError,OverflowError,ZeroDivisionError):
        return None

def sample_curve(expr,var,lo,hi,count=401):
    if not isinstance(var,s.Symbol) or not isinstance(expr,s.Expr) or expr.free_symbols-{var}:
        raise ValueError("Une expression avec une seule variable libre est attendue.")
    return [[x,real_sample(expr,{var:x})] for i in range(count) for x in [lo+(hi-lo)*i/(count-1)]]

def curves(expressions,var,a,b):
    if not isinstance(expressions,list) or not 1<=len(expressions)<=5:
        raise ValueError("Liste de 1 à 5 fonctions.")
    lo,hi=graph_bounds(a,b)
    out=result(s.Tuple(*expressions),["Tracé numérique de 401 points par courbe. Zoom sur les points calculés, sans rééchantillonnage."])
    out["curves"]=[{"label":str(f),"points":sample_curve(f,var,lo,hi)} for f in expressions]
    return out

def intersection(f,g,var,a,b):
    out=curves([f,g],var,a,b)
    roots=s.solveset(f-g,var,domain=s.Interval(a,b))
    out["markers"]=[]
    if isinstance(roots,s.FiniteSet) and len(roots)<=100:
        for root in roots:
            y=real_sample(f,{var:root})
            if y is not None: out["markers"].append([float(root),y])
    out.update(result(roots,["Résoudre f(x) − g(x) = 0 sur l’intervalle.", "Les marqueurs correspondent aux solutions réelles finies calculées. Si SymPy renvoie un ensemble implicite, le calcul reste non résolu."]))
    return out

def tangente(f,var,x0,a,b):
    if not isinstance(var,s.Symbol): raise ValueError("Variable attendue.")
    y0=f.subs(var,x0); slope=s.diff(f,var).subs(var,x0)
    if y0.is_real is not True or slope.is_real is not True or y0.is_finite is not True or slope.is_finite is not True: raise ValueError("Tangente réelle finie non définie.")
    line=s.simplify(y0+slope*(var-x0))
    out=curves([f,line],var,a,b)
    out.update(result(line,[f"f({x0}) = {y0}.",f"f′({x0}) = {slope}.","Tangente : y = f(a) + f′(a)(x−a)."]))
    out["markers"]=[[float(x0),float(y0)]]
    return out

def surface(f,x,y,a,b,c,d):
    if not isinstance(x,s.Symbol) or not isinstance(y,s.Symbol) or x==y or not isinstance(f,s.Expr) or f.free_symbols-{x,y}:
        raise ValueError("Expression à deux variables distinctes.")
    xmin,xmax=graph_bounds(a,b); ymin,ymax=graph_bounds(c,d)
    n=21
    xs=[xmin+(xmax-xmin)*i/(n-1) for i in range(n)]
    ys=[ymin+(ymax-ymin)*i/(n-1) for i in range(n)]
    mesh=[[real_sample(f,{x:u,y:v}) for u in xs] for v in ys]
    out=result(f,["Surface z = f(x,y), grille de 21 × 21 points. Les trois axes sont normalisés séparément pour l’affichage."])
    out["surface"]={"x":xs,"y":ys,"z":mesh}
    return out

def lancer(v,angle):
    positive(v,"vitesse")
    if angle.is_real is not True or not 0<angle<90: raise ValueError("Angle en degrés entre 0 et 90.")
    speed=float(v); theta=angle*s.pi/180; vx=speed*float(s.cos(theta)); vy=speed*float(s.sin(theta)); g=9.80665
    duration=2*vy/g
    if not 0<duration<=1e6: raise ValueError("Durée hors limites.")
    points=[[vx*t,max(0,vy*t-g*t*t/2)] for i in range(401) for t in [duration*i/400]]
    out=result(s.Float(vx*duration,8),[f"Durée réelle : {duration:.4g} s.", "Trajectoire idéale dans le vide, sol horizontal. Animation normalisée à 4 secondes."],"m")
    out["curves"]=[{"label":"Trajectoire (m)","points":points}]
    out["animation"]=True
    return out

# Dimensions : masse, longueur, temps, courant, température, quantité de matière.
D0=(0,0,0,0,0,0)
UNITS={}
def unit(name,factor,dims):
    UNITS[name]=(s.Rational(factor),dims)
for name,factor,dims in [
    ("1",1,D0),("kg",1,(1,0,0,0,0,0)),("g","0.001",(1,0,0,0,0,0)),
    ("mg","0.000001",(1,0,0,0,0,0)),("t",1000,(1,0,0,0,0,0)),
    ("m",1,(0,1,0,0,0,0)),("km",1000,(0,1,0,0,0,0)),("cm","0.01",(0,1,0,0,0,0)),
    ("mm","0.001",(0,1,0,0,0,0)),("um","1e-6",(0,1,0,0,0,0)),("nm","1e-9",(0,1,0,0,0,0)),
    ("s",1,(0,0,1,0,0,0)),("ms","0.001",(0,0,1,0,0,0)),("min",60,(0,0,1,0,0,0)),
    ("h",3600,(0,0,1,0,0,0)),("day",86400,(0,0,1,0,0,0)),
    ("A",1,(0,0,0,1,0,0)),("mA","0.001",(0,0,0,1,0,0)),("K",1,(0,0,0,0,1,0)),
    ("mol",1,(0,0,0,0,0,1)),("mmol","0.001",(0,0,0,0,0,1)),
    ("L","0.001",(0,3,0,0,0,0)),("mL","1e-6",(0,3,0,0,0,0)),
    ("Hz",1,(0,0,-1,0,0,0)),("kHz",1000,(0,0,-1,0,0,0)),("MHz",1000000,(0,0,-1,0,0,0)),
    ("N",1,(1,1,-2,0,0,0)),("J",1,(1,2,-2,0,0,0)),("kJ",1000,(1,2,-2,0,0,0)),
    ("eV","1.602176634e-19",(1,2,-2,0,0,0)),("kWh",3600000,(1,2,-2,0,0,0)),
    ("W",1,(1,2,-3,0,0,0)),("kW",1000,(1,2,-3,0,0,0)),
    ("Pa",1,(1,-1,-2,0,0,0)),("kPa",1000,(1,-1,-2,0,0,0)),("bar",100000,(1,-1,-2,0,0,0)),
    ("atm",101325,(1,-1,-2,0,0,0)),("C",1,(0,0,1,1,0,0)),
    ("V",1,(1,2,-3,-1,0,0)),("mV","0.001",(1,2,-3,-1,0,0)),
    ("ohm",1,(1,2,-3,-2,0,0)),("kohm",1000,(1,2,-3,-2,0,0)),
    ("F",1,(-1,-2,4,2,0,0)),("uF","1e-6",(-1,-2,4,2,0,0)),
    ("H",1,(1,2,-2,-2,0,0)),("T",1,(1,0,-2,-1,0,0)),("Wb",1,(1,2,-2,-1,0,0)),
    ("Bq",1,(0,0,-1,0,0,0)),("Gy",1,(0,2,-2,0,0,0))
]: unit(name,factor,dims)

def unit_parse(text):
    if not isinstance(text,str) or not text or len(text)>80: raise ValueError("Unité entre guillemets (80 caractères max.).")
    text=text.replace("^","**").replace("µ","u").replace("μ","u").replace("Ω","ohm").replace("²","**2").replace("³","**3").replace("·","*")
    def visit(node):
        if isinstance(node,ast.Name) and node.id in UNITS: return UNITS[node.id]
        if isinstance(node,ast.Constant) and type(node.value) is int and node.value==1: return UNITS["1"]
        if isinstance(node,ast.BinOp):
            a,da=visit(node.left)
            if isinstance(node.op,ast.Pow):
                exponent=node.right
                sign=-1 if isinstance(exponent,ast.UnaryOp) and isinstance(exponent.op,ast.USub) else 1
                if sign==-1: exponent=exponent.operand
                if not isinstance(exponent,ast.Constant) or type(exponent.value) is not int or abs(exponent.value)>12:
                    raise ValueError("Exposants entiers entre -12 et 12.")
                k=sign*exponent.value
                return a**k,tuple(k*x for x in da)
            if isinstance(node.op,(ast.Mult,ast.Div)):
                b,db=visit(node.right); sign=1 if isinstance(node.op,ast.Mult) else -1
                return a*b**sign,tuple(x+sign*y for x,y in zip(da,db))
        raise ValueError("Unité inconnue ou syntaxe invalide ; utiliser * et /.")
    return visit(ast.parse(text,mode="eval").body)

def real(x,name):
    if getattr(x,"is_real",False) is not True or x.is_finite is not True: raise ValueError(f"{name} doit être réel et fini.")
    return x

def nonnegative(x,name):
    real(x,name)
    if x.is_nonnegative is not True: raise ValueError(f"{name} doit être positif ou nul.")
    return x

def dimension_text(dims):
    return " ".join(f"{key}^{v}" if v!=1 else key for key,v in zip(("M","L","T","I","Θ","N"),dims) if v) or "sans dimension"

def convertir(value,source,target):
    real(value,"valeur")
    if source in ("degC","degF","K") and target in ("degC","degF","K"):
        kelvin=value if source=="K" else value+s.Rational("273.15") if source=="degC" else (value-32)*s.Rational(5,9)+s.Rational("273.15")
        nonnegative(kelvin,"température absolue")
        out=kelvin if target=="K" else kelvin-s.Rational("273.15") if target=="degC" else (kelvin-s.Rational("273.15"))*s.Rational(9,5)+32
        return result(out,["Conversion de températures absolues via le kelvin."],target)
    a,da=unit_parse(source); b,db=unit_parse(target)
    if da!=db: raise ValueError("Dimensions incompatibles : "+dimension_text(da)+" et "+dimension_text(db))
    return result(value*a/b,[f"Dimensions : {dimension_text(da)}.",f"Valeur en SI = {value} × {a}.",f"Facteur de conversion = {a/b}."],target)

def dimension(units):
    factor,dims=unit_parse(units)
    return result(dimension_text(dims),["Facteur vers les unités SI : "+str(factor)])

def newton(m,a):
    return result(positive(m,"m")*real(a,"a"),["Deuxième loi de Newton : F = ma (composante algébrique)."],"N")

def mrua(x0,v0,a,t):
    for x,name in [(x0,"x₀"),(v0,"v₀"),(a,"a")]: real(x,name)
    nonnegative(t,"temps")
    x=x0+v0*t+a*t*t/2; v=v0+a*t
    return result(x,["Accélération constante ; x(t) = x₀ + v₀t + ½at².",f"Vitesse finale : {v} m/s."],"m")

def pesanteur(m,h):
    return result(positive(m,"m")*s.Rational("9.80665")*real(h,"h"),["Epp = mgh, g = 9,80665 m/s², altitude relative."],"J")

def ressort(k,x):
    return result(positive(k,"raideur")*real(x,"déplacement")**2/2,["Énergie potentielle élastique : ½kx²."],"J")

def pendule(l,g):
    return result(2*s.pi*s.sqrt(positive(l,"longueur")/positive(g,"g")),["T = 2π√(L/g), approximation des petits angles."],"s")

def orbite(m,r):
    g=s.Rational("6.67430e-11")
    return result(2*s.pi*s.sqrt(positive(r,"rayon")**3/(g*positive(m,"masse centrale"))),
        ["Période orbitale circulaire : T = 2π√(r³/GM), masse du satellite négligeable."],"s")

def resistances(values,mode):
    if not isinstance(values,list) or not 1<=len(values)<=50: raise ValueError("Liste de 1 à 50 résistances.")
    for v in values: positive(v,"résistance")
    if mode=="serie": return result(sum(values),["En série, R = ΣRᵢ."],"ohm")
    if mode=="parallele": return result(1/sum(1/v for v in values),["En parallèle, 1/R = Σ(1/Rᵢ)."],"ohm")
    raise ValueError('Mode "serie" ou "parallele".')

def joule(r,i,t):
    return result(positive(r,"résistance")*real(i,"courant")**2*nonnegative(t,"durée"),["E = RI²t."],"J")

def rc(r,cap,u,t):
    tau=positive(r,"résistance")*positive(cap,"capacité")
    return result(real(u,"tension")*(1-s.exp(-nonnegative(t,"temps")/tau)),[f"Constante de temps τ = RC = {tau} s.","Condensateur initialement déchargé : Uc = U(1−e^(−t/RC))."],"V")

def rlc(r,l,cap,f):
    w=2*s.pi*positive(f,"fréquence"); x=w*positive(l,"inductance")-1/(w*positive(cap,"capacité"))
    return result(s.sqrt(nonnegative(r,"résistance")**2+x*x),["Circuit RLC série sinusoïdal : |Z| = √(R² + (ωL−1/(ωC))²)."],"ohm")

def snell(n1,n2,angle):
    positive(n1,"n₁");positive(n2,"n₂");real(angle,"angle")
    if not 0<=angle<=90: raise ValueError("Angle d'incidence entre 0 et 90 degrés.")
    ratio=n1*s.sin(angle*s.pi/180)/n2
    if ratio>1: return result("Réflexion totale",["n₁ sin(i) > n₂ : pas de rayon réfracté."])
    return result(s.simplify(s.asin(ratio)*180/s.pi),["Loi de Snell-Descartes : n₁ sin(i) = n₂ sin(r)."],"deg")

def lentille(f,objet):
    real(f,"focale algébrique");real(objet,"distance objet")
    if f==0 or objet==0: raise ValueError("Distances non nulles.")
    inv=1/f+1/objet
    if inv==0: return result("Image à l’infini",["Relation de conjugaison de Descartes."])
    image=1/inv
    return result(image,["1/OA′ − 1/OA = 1/f′ ; distances algébriques.",f"Grandissement γ = {image/objet}."],"m")

def photon(f):
    return result(s.Rational("6.62607015e-34")*positive(f,"fréquence"),["E = hν."],"J")

def chaleur(m,cp,dt):
    return result(positive(m,"masse")*positive(cp,"capacité thermique massique")*real(dt,"variation T"),["Q = mcΔT, sans changement de phase."],"J")

def rendement(useful,total):
    nonnegative(useful,"énergie utile");positive(total,"énergie reçue")
    if useful>total: raise ValueError("Énergie utile supérieure à l’énergie reçue.")
    return result(100*useful/total,["η = Eutile/Ereçue × 100."],"%")

def lorentz(v):
    real(v,"vitesse");c0=s.Integer(299792458)
    if abs(v)>=c0: raise ValueError("La vitesse doit vérifier |v| < c.")
    return result(1/s.sqrt(1-(v/c0)**2),["γ = 1/√(1−v²/c²), relativité restreinte."])

def energie_repos(m):
    return result(nonnegative(m,"masse")*s.Integer(299792458)**2,["E₀ = mc²."],"J")

def de_broglie(p):
    return result(s.Rational("6.62607015e-34")/positive(p,"quantité de mouvement"),["λ = h/p ; p en kg·m/s."],"m")

FUNCTIONS={
    "convertir":convertir,"dimension":dimension,"newton":newton,"mrua":mrua,"pesanteur":pesanteur,
    "ressort":ressort,"pendule":pendule,"orbite":orbite,"resistances":resistances,"joule":joule,
    "rc":rc,"rlc":rlc,"snell":snell,"lentille":lentille,"photon":photon,"chaleur":chaleur,
    "rendement":rendement,"lorentz":lorentz,"energie_repos":energie_repos,"de_broglie":de_broglie,
    "curves":curves,"intersection":intersection,"tangente":tangente,"surface":surface,"lancer":lancer,
    "suite_arith":suite_arith,"suite_geo":suite_geo,"stats":stats,"taylor":taylor,
    "gaz":gaz,"projectile":projectile,"radioactif":radioactif,"n_masse":n_masse,
    "avancement":avancement,"adn":adn,"logistique":logistique,
    "sin":s.sin,"cos":s.cos,"tan":s.tan,"asin":s.asin,"acos":s.acos,"atan":s.atan,
    "sqrt":s.sqrt,"exp":s.exp,"ln":s.log,"log":s.log,"abs":s.Abs,"factorial":s.factorial,
    "derivative":s.diff,"diff":s.diff,"integrate":integrate,"limit":s.limit,"sum":summation,
    "product":product,"factor":s.factor,"expand":s.expand,"simplify":s.simplify,
    "solve":solve,"Eq":s.Eq,"approx":s.N,"matrix":s.Matrix,"det":lambda a:a.det(),
    "inverse":lambda a:a.inv(),"trinome":trinome,"binomiale":binomiale,"eqdiff":eqdiff,
    "ohm":ohm,"cinetique":cinetique,"onde":onde,"gravitation":gravitation,
    "dilution":dilution,"ph":ph,"masse":masse,"equilibre":equilibre,"incertitude":incertitude,
    "hardy":hardy,"croissance":croissance,"generation":generation,"dilution_serie":dilution_serie,
    "plot":plot
}
CONSTANTS={"pi":s.pi,"e":s.E,"I":s.I,"inf":s.oo,"c":s.Integer(299792458),
    "NA":s.Integer(602214076)*10**15,"h":s.Rational("6.62607015e-34")}
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}

def parse(text):
    text=text.strip().replace("×","*").replace("÷","/").replace("−","-").replace("^","**").replace("π","pi")
    if not text or len(text)>500: raise ValueError("Expression vide ou trop longue (500 caractères max.).")
    tree=ast.parse(text,mode="eval")
    if sum(1 for _ in ast.walk(tree))>180: raise ValueError("Expression trop complexe.")
    def visit(node):
        if isinstance(node,ast.Constant):
            if type(node.value) in (int,float):
                literal=ast.get_source_segment(text,node).replace("_","")
                return s.Rational(literal)
            if isinstance(node.value,str): return node.value
        if isinstance(node,ast.Name):
            if node.id in CONSTANTS: return CONSTANTS[node.id]
            if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]{0,20}",node.id): return s.Symbol(node.id)
        if isinstance(node,ast.UnaryOp) and type(node.op) in (ast.UAdd,ast.USub):
            value=visit(node.operand)
            return value if isinstance(node.op,ast.UAdd) else -value
        if isinstance(node,ast.BinOp) and type(node.op) in OPS:
            a,b=visit(node.left),visit(node.right)
            if not isinstance(a,s.Expr) or not isinstance(b,s.Expr): raise ValueError("Opérandes numériques ou symboliques attendus.")
            if isinstance(node.op,ast.Pow) and b.is_number and abs(b)>10000: raise ValueError("Exposant trop grand.")
            if isinstance(node.op,ast.Div) and b==0: raise ValueError("Division par zéro.")
            return OPS[type(node.op)](a,b)
        if isinstance(node,(ast.List,ast.Tuple)): return [visit(i) for i in node.elts]
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in FUNCTIONS and not node.keywords:
            return FUNCTIONS[node.func.id](*[visit(arg) for arg in node.args])
        raise ValueError("Syntaxe non autorisée ou fonction inconnue.")
    return visit(tree.body)

def calculate(text):
    value=parse(text)
    if isinstance(value,dict): return value
    if isinstance(value,str): raise ValueError("Une chaîne seule n'est pas un calcul.")
    return result(value)

def calculate_json(text):
    try:
        return json.dumps(calculate(text),ensure_ascii=False,allow_nan=False)
    except (ValueError,TypeError,ZeroDivisionError,SyntaxError,NotImplementedError,OverflowError,AttributeError) as error:
        return json.dumps({"error":str(error)},ensure_ascii=False)

def selftest():
    cases={
        "1/3+1/6":"1/2", "0.1+0.2":"3/10", "derivative(x^3,x)":"3*x**2",
        "integrate(x,x,0,2)":"2", "limit(sin(x)/x,x,0)":"1",
        "solve(x^2-5*x+6,x)":"[2, 3]", "det(matrix([[1,2],[3,4]]))":"-2",
        "binomiale(2,1/2,1)":"1/2", "ohm(10,2)":"20", "cinetique(2,3)":"9",
        "generation(10,3)":"80", "hardy(1/2)":"AA : 1/4 ; Aa : 1/2 ; aa : 1/4",
        'equilibre("C3H8+O2=CO2+H2O")':"C3H8 + 5 O2 → 3 CO2 + 4 H2O",
        "incertitude(3,4)":"5", "eqdiff(0,2,1)":"2*x + 1"
    }
    for expression,expected in cases.items():
        actual=calculate(expression)["text"]
        assert actual==expected, (expression,actual,expected)
    for invalid in ["1/0","__import__('os')","x.__class__","hardy(2)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert len(calculate("plot(x^2,x,-2,2)")["points"])==401
    assert abs(float(calculate('masse("Ca(OH)2")')["text"])-74.092)<0.001
    more = {"suite_arith(2,3,4)":"14","suite_geo(2,3,4)":"162",
        "radioactif(80,6,2)":"10","n_masse(18,18)":"1",
        "avancement([-2,-1,2],[4,1,0])":"ξmax = 1 mol ; réactifs limitants : 2",
        'adn("ACGT")':"4 bases ; GC = 50.00 %","logistique(10,100,1,0)":"10"}
    for expression, expected in more.items():
        assert calculate(expression)["text"]==expected,expression
    assert "<mfrac>" in calculate("1/3")["mathml"]
    assert "&#960;" in calculate("pi")["mathml"]
    assert "moyenne = 2" in calculate("stats([1,2,3])")["text"]
    assert float(calculate("gaz(1,300,1)")["text"])>2494
    assert abs(float(calculate("projectile(10,45)")["text"])-10.19716)<0.001
    assert len(calculate("curves([x,x^2],x,-2,2)")["curves"])==2
    assert sorted(calculate("intersection(x^2,1,x,-2,2)")["markers"])==[[-1.0,1.0],[1.0,1.0]]
    assert calculate("tangente(x^2,x,1,-2,2)")["text"]=="2*x - 1"
    assert len(calculate("surface(x*y,x,y,-1,1,-1,1)")["surface"]["z"])==21
    assert calculate("lancer(10,45)")["animation"] is True
    physics = {
        'convertir(90,"km/h","m/s")':"25", 'convertir(1,"bar","Pa")':"100000",
        'convertir(0,"degC","K")':"5463/20", 'convertir(32,"degF","degC")':"0",
        'convertir(1,"m/s^2","cm/s^2")':"100", 'dimension("N*m")':"M L^2 T^-2",
        "newton(2,3)":"6","mrua(0,0,2,3)":"9","ressort(100,0.2)":"2",
        'resistances([100,100],"parallele")':"50",'resistances([100,200],"serie")':"300",
        "joule(10,2,3)":"120","rc(1000,1e-6,5,0)":"0","snell(1.5,1,60)":"Réflexion totale",
        "snell(1,1,30)":"30","lentille(0.1,-0.2)":"1/5","chaleur(2,4200,10)":"84000",
        "rendement(80,100)":"80","lorentz(0)":"1","energie_repos(0)":"0"
    }
    for expression,expected in physics.items():
        actual=calculate(expression)["text"]
        assert actual==expected,(expression,actual,expected)
    for invalid in ['convertir(1,"kg","m")','convertir(-1,"K","degC")',"lorentz(c)","pendule(0,9.81)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    return len(cases)+6+len(more)+10+len(physics)+4

if __name__=="__main__":
    print(f"{selftest()} vérifications réussies.")
