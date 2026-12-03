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
    if x.is_real is not True or x.is_finite is not True or x.is_positive is not True:
        raise ValueError(f"{name} doit être strictement positif.")
    return x

def probability(x):
    if x.is_real is not True or x.is_finite is not True or not 0 <= x <= 1:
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
            if t not in ELEMENTS: raise ValueError(f"Élément inconnu : {t}")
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
    composition,charge=species(formula)
    if not composition or any(e not in MASSES for e in composition): raise ValueError("Masse atomique non renseignée.")
    terms=[s.Rational(MASSES[e])*n for e,n in composition.items()]
    return result(s.N(sum(terms),10), [f"{e} : {n} × {MASSES[e]}" for e,n in composition.items()], "g/mol")

def equilibre(equation):
    return equilibre_chimie(equation)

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

def bounded_range(a,b):
    if a.is_Integer and b.is_Integer and abs(b-a)>10000: raise ValueError("Intervalle entier trop grand (10 000 termes maximum).")

def summation(f,k,a,b):
    bounded_range(a,b)
    return s.summation(f,(k,a,b))

def product(f,k,a,b):
    bounded_range(a,b)
    return s.product(f,(k,a,b))

def bounded_diff(expr,*args):
    # Forme publique : dérivation par variables et ordres entiers bornés.
    if not isinstance(expr,s.Expr) or len(args)>8: raise ValueError("Dérivation : expression scalaire, au plus huit arguments.")
    total=0
    i=0
    while i<len(args):
        variable=args[i]
        if not isinstance(variable,s.Symbol):
            raise ValueError("Variable attendue avant chaque ordre de dérivation.")
        i+=1
        order=1
        if i<len(args) and getattr(args[i],"is_Integer",False):
            order=int(args[i])
            if not 0<=order<=12:raise ValueError("Ordre entier de 0 à 12 attendu.")
            i+=1
        total+=order
    if total>12:raise ValueError("Ordre total maximal 12.")
    return s.diff(expr,*args)

def bounded_factorial(n):
    if n.is_number and (n.is_Integer is not True or not 0<=n<=10000):
        raise ValueError("Factorielle numérique : entier de 0 à 10 000.")
    return s.factorial(n)

def bounded_approx(expr,digits=s.Integer(15)):
    if digits.is_Integer is not True or not 1<=digits<=1000: raise ValueError("Précision entière de 1 à 1000 chiffres.")
    return s.N(expr,int(digits))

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

def implicite(f,x,y,a,b,c,d):
    """Approximate polynomial zero contour using bounded marching triangles."""
    import math
    if not isinstance(x,s.Symbol) or not isinstance(y,s.Symbol) or x==y or not isinstance(f,s.Expr) or f.free_symbols-{x,y}:
        raise ValueError("Expression polynomiale à deux variables distinctes attendue.")
    def degree(node):
        if not node.free_symbols:return 0
        if node in (x,y):return 1
        if isinstance(node,s.Add):return max(map(degree,node.args))
        if isinstance(node,s.Mul):return sum(map(degree,node.args))
        if isinstance(node,s.Pow) and node.exp.is_Integer and 0<=node.exp<=8:
            return degree(node.base)*int(node.exp)
        raise ValueError("Polynôme de degré total 8 maximum.")
    if degree(f)>8:raise ValueError("Polynôme de degré total 8 maximum.")
    poly=s.Poly(f,x,y)
    if poly.is_zero:raise ValueError("Le polynôme nul décrit tout le plan.")
    terms=[]
    for (i,j),coef in poly.terms():
        v=float(real(coef,"coefficient"))
        if not math.isfinite(v) or abs(v)>1e100 or (v==0 and coef!=0):
            raise ValueError("Coefficient hors limites numériques.")
        terms.append((i,j,v))
    scale=max(abs(v) for _,_,v in terms)
    terms=[(i,j,v/scale) for i,j,v in terms]
    xmin,xmax=graph_bounds(a,b);ymin,ymax=graph_bounds(c,d)
    if max(map(abs,(xmin,xmax,ymin,ymax)))>10000:raise ValueError("Fenêtre limitée à ±10 000.")
    n=41
    xs=[xmin+(xmax-xmin)*i/(n-1) for i in range(n)]
    ys=[ymin+(ymax-ymin)*i/(n-1) for i in range(n)]
    z=[[math.fsum(v*u**i*w**j for i,j,v in terms) for u in xs] for w in ys]
    segments=[]
    def triangle(vertices):
        hits=[]
        def add(p):
            if p not in hits:hits.append(p)
        for k in range(3):
            p,q=vertices[k],vertices[(k+1)%3]
            v,w=p[2],q[2]
            if v==0:add(p[:2])
            if w==0:add(q[:2])
            if (v<0<w) or (w<0<v):
                t=v/(v-w);add((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
        if len(hits)==2:segments.extend([list(hits[0]),list(hits[1]),[None,None]])
    for j in range(n-1):
        for i in range(n-1):
            p=(xs[i],ys[j],z[j][i]);q=(xs[i+1],ys[j],z[j][i+1])
            r=(xs[i+1],ys[j+1],z[j+1][i+1]);t=(xs[i],ys[j+1],z[j+1][i])
            triangle((p,q,r));triangle((p,r,t))
    out=result(s.Eq(f,0,evaluate=False),["Tracé implicite numérique : grille de 41 × 41 points et interpolation linéaire.", "Approximation non certifiée : les tangences, racines isolées ou composantes fines peuvent être manquées."])
    if segments:
        out["curves"]=[{"label":"F(x,y) = 0","points":segments}]
        out["equalAxes"]=True
        out["graphBounds"]=[xmin,xmax,ymin,ymax]
    else:out["steps"].append("Aucun segment détecté dans cette fenêtre ; cela ne prouve pas l’absence de solution.")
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


# Catalogue des 118 symboles, dans l'ordre des numéros atomiques.
ELEMENTS="H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split()
MASSES.update(dict(zip(
    "Be Sc Ti V Ga Ge As Se Kr Rb Sr Y Zr Nb Mo Ru Rh Pd Cd In Sn Sb Te Xe Cs La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Bi Th Pa".split(),
    "9.0122 44.956 47.867 50.942 69.723 72.630 74.922 78.971 83.798 85.468 87.62 88.906 91.224 92.906 95.95 101.07 102.91 106.42 112.41 114.82 118.71 121.76 127.60 131.29 132.91 138.91 140.12 140.91 144.24 150.36 151.96 157.25 158.93 162.50 164.93 167.26 168.93 173.05 174.97 178.49 180.95 183.84 186.21 190.23 192.22 195.08 196.97 200.59 204.38 208.98 232.04 231.04".split()
)))

def element(symbol):
    if not isinstance(symbol,str) or symbol not in ELEMENTS: raise ValueError("Symbole chimique exact attendu, par exemple Fe.")
    z=ELEMENTS.index(symbol)+1
    mass=MASSES.get(symbol)
    return result(f"{symbol} — Z = {z} ; masse atomique relative : "+(mass if mass else "non renseignée"),
        ["Le numéro atomique Z est le nombre de protons.", "Masses atomiques usuelles arrondies, non adaptées aux calculs isotopiques de précision." if mass else "Pour cet élément, utiliser les données de l’isotope concerné."])

def species(formula):
    if not isinstance(formula,str) or not formula or len(formula)>100: raise ValueError("Espèce chimique invalide.")
    if formula=="e[-]": return {},-1
    match=re.fullmatch(r"(.+?)\[(\d*)([+-])\]",formula)
    charge=0
    if match:
        formula=match[1]; charge=int(match[2] or "1")*(1 if match[3]=="+" else -1)
        if not 1<=abs(charge)<=20: raise ValueError("Charge ionique hors limites.")
    counts={}
    for i,part in enumerate(re.split("[·.]",formula)):
        m=re.fullmatch(r"(\d+)?(.+)",part)
        if not m or (i==0 and m[1]): raise ValueError("Coefficient initial interdit ; hydrates : CuSO4·5H2O.")
        scale=int(m[1] or "1")
        if not 1<=scale<=1000: raise ValueError("Coefficient d'hydrate hors limites.")
        for e,n in atoms(m[2]).items(): counts[e]=counts.get(e,0)+scale*n
    return counts,charge

def split_reaction(equation):
    if not isinstance(equation,str) or len(equation)>220 or equation.count("=")!=1: raise ValueError("Une équation avec = ; ions Fe[3+], Cl[-], e[-].")
    left,right=([p.strip() for p in re.split(r"\+(?![^\[]*\])",side)] for side in equation.split("="))
    formulas=left+right
    if not 2<=len(formulas)<=12 or any(not f for f in formulas): raise ValueError("De 2 à 12 espèces non vides.")
    if len(set(formulas))!=len(formulas): raise ValueError("Simplifier les espèces identiques des deux côtés et les doublons.")
    parsed=[species(f) for f in formulas]
    keys=sorted(set().union(*(c for c,q in parsed)))
    rows=[[c.get(e,0)*(1 if j<len(left) else -1) for j,(c,q) in enumerate(parsed)] for e in keys]
    rows.append([q*(1 if j<len(left) else -1) for j,(c,q) in enumerate(parsed)])
    matrix=s.Matrix(rows)
    basis=matrix.nullspace()
    if len(basis)!=1: raise ValueError("Équilibrage non unique ou impossible avec ces seules espèces.")
    v=basis[0]; scale=s.ilcm(*[x.q for x in v]); coefficients=[int(x*scale) for x in v]
    if all(x<0 for x in coefficients): coefficients=[-x for x in coefficients]
    if any(x<=0 for x in coefficients): raise ValueError("Pas d'équilibrage strictement positif.")
    assert matrix*s.Matrix(coefficients)==s.zeros(matrix.rows,1)
    return left,right,coefficients,keys

def equilibre_chimie(equation):
    left,right,coefs,keys=split_reaction(equation)
    formulas=left+right
    labels=[(str(c)+" " if c!=1 else "")+f for c,f in zip(coefs,formulas)]
    return result(" + ".join(labels[:len(left)])+" → "+" + ".join(labels[len(left):]),
        ["Conservation des éléments : "+", ".join(keys)+".","Conservation de la charge électrique totale.","Coefficients entiers minimaux : "+str(coefs)])

def composition(formula):
    counts,charge=species(formula)
    if not counts: raise ValueError("Pas de masse molaire pour l'électron dans ce modèle.")
    missing=[e for e in counts if e not in MASSES]
    if missing: raise ValueError("Masse atomique non renseignée : "+", ".join(missing))
    terms={e:s.Rational(MASSES[e])*n for e,n in counts.items()}
    total=sum(terms.values())
    out=result(s.N(total,10),["Masse des électrons négligée pour les ions.",f"Charge : {charge:+d}.","Pourcentages massiques calculés avec les masses usuelles."],"g/mol")
    out["table"]={"headers":["Élément","Atomes","Masse (g/mol)","% massique"],"rows":[[e,str(counts[e]),str(s.N(m,7)),str(s.N(100*m/total,6))] for e,m in terms.items()]}
    return out

def avancement_chimie(equation,initial):
    left,right,coefs,keys=split_reaction(equation)
    formulas=left+right
    if not isinstance(initial,list) or len(initial)!=len(formulas): raise ValueError("Une quantité initiale en mol par espèce, dans l'ordre de l'équation.")
    for x in initial: nonnegative(x,"quantité")
    signed=[-c if i<len(left) else c for i,c in enumerate(coefs)]
    xi=min(n/(-a) for n,a in zip(initial,signed) if a<0)
    final=[n+a*xi for n,a in zip(initial,signed)]
    limiting=[f for f,a,n in zip(formulas,signed,final) if a<0 and n==0]
    out=result(xi,["Réaction supposée totale ; équation équilibrée automatiquement.","Réactifs limitants : "+", ".join(limiting)+".","nᵢ = nᵢ,₀ + νᵢξ."],"mol")
    out["table"]={"headers":["Espèce","ν","Initial (mol)","À ξ","Final (mol)"],"rows":[[f,str(a),str(n),str(n)+" "+("+" if a>0 else "−")+" "+str(abs(a))+"ξ",str(end)] for f,a,n,end in zip(formulas,signed,initial,final)]}
    return out

def concentration(n,v):
    return result(nonnegative(n,"quantité")/positive(v,"volume"),["C = n/V ; n en mol, V en L."],"mol/L")

def beer_lambert(epsilon,l,c):
    return result(positive(epsilon,"epsilon")*positive(l,"longueur")*nonnegative(c,"concentration"),
        ["A = εℓC ; ε en L/(mol·cm), ℓ en cm, C en mol/L. Solution diluée."])

def conductivite(lambdas,concentrations):
    if not isinstance(lambdas,list) or not isinstance(concentrations,list) or not 1<=len(lambdas)==len(concentrations)<=20: raise ValueError("Deux listes de même taille.")
    return result(sum(nonnegative(a,"conductivité molaire")*nonnegative(b,"concentration") for a,b in zip(lambdas,concentrations)),
        ["σ = Σλᵢcᵢ ; λ en S·m²/mol et c en mol/m³. Solution diluée."],"S/m")

def ideal_ph(acid,base,ka=None):
    # Bilan de charge en solution idéale, Kw = 10^-14 à 25 °C.
    import math
    a,b=float(acid),float(base)
    k=None if ka is None else float(ka)
    if not 0<=a<=10 or not 0<=b<=10 or (k is not None and not 1e-14<=k<=1e4): raise ValueError("Concentrations 0 à 10 mol/L ; Ka entre 10^-14 et 10^4.")
    def charge(p):
        h=10**(-p)
        negative=a if k is None else a*k/(k+h)
        return h+b-1e-14/h-negative
    lo,hi=-2.,16.
    for _ in range(90):
        mid=(lo+hi)/2
        if charge(mid)>0: lo=mid
        else: hi=mid
    return (lo+hi)/2

def ph_acide(c,pka=None):
    positive(c,"concentration")
    if pka is not None: real(pka,"pKa")
    k=None if pka is None else 10**(-pka)
    return result(s.Float(ideal_ph(c,0,k),10),["Acide monoprotique fort si pKa absent ; sinon acide faible.","Bilan de charge et autoprotolyse de l'eau à 25 °C, solution idéale."])

def ph_base(c):
    return result(s.Float(ideal_ph(0,positive(c,"concentration")),10),["Base forte monovalente, solution idéale à 25 °C."])

def tampon(pka,acide,base):
    return result(real(pka,"pKa")+s.log(positive(base,"base")/positive(acide,"acide"),10),
        ["Henderson-Hasselbalch : pH = pKa + log([A−]/[HA]).","Approximation tampon, concentrations d'équilibre dans les mêmes unités."])

def titrage(ca,va,cb,vb,pka=None):
    positive(ca,"Ca");positive(va,"Va");positive(cb,"Cb");nonnegative(vb,"Vb")
    if pka is not None: real(pka,"pKa")
    k=None if pka is None else 10**(-pka)
    veq=ca*va/cb
    def at(v):
        return ideal_ph(ca*va/(va+v),cb*v/(va+v),k)
    out=result(s.Float(at(vb),10),[f"Volume équivalent = {veq} (même unité que Va).","Acide monoprotique titré par une base forte monovalente, solution idéale à 25 °C.","Courbe : pH en fonction du volume ajouté (même unité que Va)."])
    maxv=float(max(2*veq,vb))
    points=[[v,at(v)] for i in range(401) for v in [maxv*i/400]]
    points.append([float(veq),at(veq)]);points.sort(key=lambda p:p[0])
    out["curves"]=[{"label":"pH selon le volume ajouté","points":points}]
    out["markers"]=[[float(veq),at(veq)]]
    return out

def quotient_raction(coefficients,activities):
    if not isinstance(coefficients,list) or not isinstance(activities,list) or not 1<=len(coefficients)==len(activities)<=20: raise ValueError("Deux listes de même taille.")
    for a in coefficients:
        if getattr(a,"is_Integer",False) is not True or a==0 or abs(a)>20: raise ValueError("Coefficients stœchiométriques entiers non nuls.")
    q=s.prod(positive(a,"activité")**n for n,a in zip(coefficients,activities))
    return q

def quotient(coefficients,activities,k=None):
    q=quotient_raction(coefficients,activities)
    steps=["Q = Π aᵢ^νᵢ, activités sans dimension ; réactifs négatifs, produits positifs."]
    if k is not None:
        positive(k,"K")
        steps.append("Sens direct favorisé." if q<k else "Sens inverse favorisé." if q>k else "Équilibre thermodynamique (Q = K).")
    return result(q,steps)

def nernst(e0,n,q):
    real(e0,"E°");positive(q,"Q")
    if getattr(n,"is_Integer",False) is not True or n<=0: raise ValueError("Nombre d'électrons entier positif.")
    return result(s.N(e0-s.Rational("8.31446261815324")*s.Rational("298.15")/(n*s.Integer(96485))*s.log(q),12),
        ["E = E° − RT/(nF) ln Q, demi-équation de réduction, 25 °C.","Q construit à partir des activités de la demi-réaction ; électrons exclus."],"V")

def ordre1(c0,k,t):
    nonnegative(c0,"C₀");positive(k,"constante");nonnegative(t,"temps")
    return result(c0*s.exp(-k*t),["Cinétique d'ordre 1 : C(t) = C₀ exp(−kt).",f"Demi-vie = {s.log(2)/k} ; unité de temps compatible avec k."],"mol/L")



# SVT : modèles pédagogiques, génétique et sciences de la Terre.
def cross_genotype(a,b):
    if not isinstance(a,str) or not isinstance(b,str) or len(a)!=len(b) or len(a) not in (2,4,6):
        raise ValueError("Génotypes de 1 à 3 loci : Aa, AaBb ou AaBbCc.")
    import itertools
    from collections import Counter
    loci=[]
    for i in range(0,len(a),2):
        x,y=a[i:i+2],b[i:i+2]
        if not re.fullmatch(r"[A-Za-z]{2}",x) or not re.fullmatch(r"[A-Za-z]{2}",y) or len(set((x+y).upper()))!=1 or x[0].upper() in loci:
            raise ValueError("Les deux parents doivent avoir les mêmes loci distincts, dans le même ordre.")
        loci.append(x[0].upper())
    gametes=lambda g:list(itertools.product(*(g[i:i+2] for i in range(0,len(g),2))))
    ga,gb=gametes(a),gametes(b)
    def offspring(x,y):
        return "".join("".join(sorted((u,v))) for u,v in zip(x,y))
    counts=Counter(offspring(x,y) for x in ga for y in gb)
    total=len(ga)*len(gb)
    out=result(f"{len(counts)} génotypes possibles",["Ségrégation mendélienne, fécondation aléatoire et assortiment indépendant des loci.", "Aucune liaison génétique ni sélection dans ce modèle."])
    out["table"]={"headers":["Génotype","Probabilité","Pourcentage"],"rows":[[g,str(s.Rational(n,total)),str(s.Rational(100*n,total))+" %"] for g,n in sorted(counts.items())]}
    out["punnett"]={"headers":["Gamètes"]+["".join(y) for y in gb],"rows":[["".join(x)]+[offspring(x,y) for y in gb] for x in ga]}
    return out

CODONS=dict(zip((a+b+c for a in "UCAG" for b in "UCAG" for c in "UCAG"),
    "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))

def sequence_clean(sequence,alphabet):
    if not isinstance(sequence,str): raise ValueError("Séquence entre guillemets.")
    seq="".join(sequence.upper().split())
    if not seq or len(seq)>400 or set(seq)-set(alphabet): raise ValueError("Séquence de 1 à 400 caractères parmi "+alphabet+".")
    return seq

def transcription(sequence,mode="codant"):
    seq=sequence_clean(sequence,"ACGT")
    if mode=="codant": rna=seq.replace("T","U")
    elif mode=="matrice": rna=seq.translate(str.maketrans("ACGT","UGCA"))[::-1]
    else: raise ValueError('Mode "codant" ou "matrice".')
    return result(rna,["ADN fourni de 5′ vers 3′ ; ARN résultat de 5′ vers 3′.","Pour le brin matrice, utiliser le complément inverse."])

def traduction(sequence,frame=0):
    seq=sequence_clean(sequence,"ACGTU")
    if "T" in seq and "U" in seq: raise ValueError("Ne pas mélanger ADN et ARN.")
    seq=seq.replace("T","U")
    if frame not in (0,1,2): raise ValueError("Cadre 0, 1 ou 2.")
    frame=int(frame)
    codons=[seq[i:i+3] for i in range(frame,len(seq)-2,3)]
    amino=[CODONS[c] for c in codons]
    out=result("".join(amino),["Code génétique standard, traduction de tous les codons complets dans le cadre indiqué.", "* = codon stop ; pas de recherche automatique du début ou de la fin d'un gène."])
    out["table"]={"headers":["Codon","Acide aminé (1 lettre)"],"rows":[[c,a] for c,a in zip(codons,amino)]}
    return out

def mutations(a,b):
    a=sequence_clean(a,"ACGT");b=sequence_clean(b,"ACGT")
    if len(a)!=len(b): raise ValueError("Séquences alignées de même longueur ; substitutions uniquement.")
    changes=[[str(i+1),x,y,"transition" if {x,y} in ({"A","G"},{"C","T"}) else "transversion"] for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    out=result(len(changes),[f"Identité : {100*(len(a)-len(changes))/len(a):.2f} %.", "Comparaison position par position, pas d’alignement automatique."])
    out["table"]={"headers":["Position","Référence","Variante","Type"],"rows":changes}
    return out

def alleles(aa,ab,bb):
    for n in (aa,ab,bb):
        if getattr(n,"is_Integer",False) is not True or n<0: raise ValueError("Effectifs entiers positifs ou nuls.")
    n=aa+ab+bb
    positive(n,"effectif")
    p=(2*aa+ab)/(2*n);q=1-p
    out=result(p,["Fréquence de A = (2NAA + NAa)/(2N).",f"Fréquence de a = {q}."])
    out["table"]={"headers":["Génotype","Observé","Attendu Hardy-Weinberg"],"rows":[["AA",str(aa),str(n*p*p)],["Aa",str(ab),str(2*n*p*q)],["aa",str(bb),str(n*q*q)]]}
    return out

def selection(p,waa,wab,wbb,n):
    probability(p)
    for w in (waa,wab,wbb): nonnegative(w,"valeur sélective")
    if getattr(n,"is_Integer",False) is not True or not 0<=n<=200: raise ValueError("De 0 à 200 générations entières.")
    p=float(p);a,b,c=map(float,(waa,wab,wbb))
    if not all(0<=w<=1 for w in (a,b,c)): raise ValueError("Valeurs sélectives relatives de 0 à 1.")
    points=[[0,p]]
    for i in range(1,int(n)+1):
        q=1-p;mean=p*p*a+2*p*q*b+q*q*c
        if mean<=0: raise ValueError("Population sans descendants dans ce modèle.")
        p=(p*p*a+p*q*b)/mean
        points.append([i,p])
    out=result(s.Float(p,10),["Population diploïde à accouplement aléatoire, sélection de viabilité seule.", "p′ = (p²wAA + pqwAa)/w moyen."])
    if n>0: out["curves"]=[{"label":"Fréquence de A","points":points}]
    return out

def enzyme(vmax,km,substrat):
    positive(vmax,"Vmax");positive(km,"Km");nonnegative(substrat,"substrat")
    v=vmax*substrat/(km+substrat)
    top=float(max(5*km,substrat))
    if not 0<top<=1e12: raise ValueError("Intervalle de concentration hors limites.")
    m,k=float(vmax),float(km)
    out=result(v,["Michaelis-Menten : v = Vmax[S]/(Km+[S]).", "Modèle simple à un substrat, vitesse initiale ; Km et [S] dans la même unité."])
    out["curves"]=[{"label":"Vitesse initiale","points":[[x,m*x/(k+x)] for i in range(201) for x in [top*i/200]]}]
    out["markers"]=[[float(substrat),float(v)]]
    return out

def shannon(counts):
    if not isinstance(counts,list) or not 1<=len(counts)<=100: raise ValueError("Liste de 1 à 100 effectifs.")
    for x in counts: nonnegative(x,"effectif")
    total=positive(sum(counts),"effectif total")
    p=[x/total for x in counts if x>0]
    h=-sum(x*s.log(x) for x in p)
    return result(s.N(h,10),["Indice de Shannon H′ = −Σpᵢ ln(pᵢ), logarithme naturel.",f"Richesse observée : {len(p)} ; effectif total : {total}."])

def simpson(counts):
    if not isinstance(counts,list) or not 1<=len(counts)<=100: raise ValueError("Liste de 1 à 100 effectifs.")
    for x in counts: nonnegative(x,"effectif")
    total=positive(sum(counts),"effectif total")
    return result(1-sum((x/total)**2 for x in counts),["Indice de diversité de Gini-Simpson : 1−Σpᵢ²."])

def densite_population(n,surface):
    return result(nonnegative(n,"effectif")/positive(surface,"surface"),["Densité = effectif / surface.","Surface en km²."],"ind/km²")

def capture_recapture(m,c,r):
    for n in (m,c,r):
        if getattr(n,"is_Integer",False) is not True or n<=0: raise ValueError("Effectifs entiers strictement positifs.")
    if r>min(m,c): raise ValueError("Recaptures supérieures aux effectifs possibles.")
    return result((m+1)*(c+1)/(r+1)-1,["Estimateur de Chapman : ((M+1)(C+1)/(R+1))−1.", "Population fermée, marques conservées, captures de probabilités comparables."])

def datation(fraction,demi):
    positive(fraction,"fraction restante");positive(demi,"demi-vie")
    if fraction>1: raise ValueError("Fraction restante au maximum 1.")
    return result(s.simplify(-demi*s.log(fraction)/s.log(2)),["t = −t½ ln(N/N₀)/ln(2).","Âge dans l’unité de la demi-vie ; système fermé et quantité initiale connue."])

def tectonique(distance,temps):
    return result(100000*nonnegative(distance,"distance")/positive(temps,"temps"),["Distance en km, durée en années, conversion en cm/an."],"cm/an")

def gradient_geothermique(t0,t1,z):
    return result((real(t1,"T₁")-real(t0,"T₀"))/positive(z,"profondeur"),["Gradient moyen ΔT/Δz ; profondeur en km, température en °C."],"°C/km")

def profondeur_echo(v,t):
    return result(positive(v,"vitesse")*nonnegative(t,"aller-retour")/2,["Distance = vt/2 ; temps aller-retour, vitesse constante."],"m")

def debit_cardiaque(fc,ves):
    return result(nonnegative(fc,"fréquence")*nonnegative(ves,"volume d'éjection")/1000,["Débit = fréquence cardiaque × volume d’éjection systolique.","Fréquence en battements/min, volume en mL ; exercice de physiologie, pas d’interprétation médicale."],"L/min")

def ventilation(fr,volume):
    return result(nonnegative(fr,"fréquence respiratoire")*nonnegative(volume,"volume courant")/1000,["Ventilation minute = fréquence × volume courant.","Fréquence en cycles/min, volume en mL ; ventilation totale et non alvéolaire."],"L/min")

def potentiel_nernst(z,inside,outside,temp=s.Integer(310)):
    if getattr(z,"is_Integer",False) is not True or z==0: raise ValueError("Valence entière non nulle.")
    positive(inside,"concentration interne");positive(outside,"concentration externe");positive(temp,"température K")
    return result(s.N(1000*s.Rational("8.31446261815324")*temp/(z*s.Integer(96485))*s.log(outside/inside),8),["Potentiel d’équilibre E = RT/(zF) ln(Cext/Cint).","Concentrations dans la même unité, température en K, approximation idéale ; pas un potentiel membranaire complet."],"mV")



# Méthodes pédagogiques : règles explicites et contrôles symboliques.
def lesson(value,steps,hints,checks=(),unit=""):
    out=result(value,steps,unit)
    out["hints"]=list(hints)
    out["checks"]=list(checks)
    return out

def resoudre_poly(lhs,rhs,x):
    if not isinstance(x,s.Symbol): raise ValueError("Variable symbolique attendue.")
    if not isinstance(lhs,s.Expr) or not isinstance(rhs,s.Expr) or (lhs.free_symbols|rhs.free_symbols)-{x}: raise ValueError("Équation polynomiale à une inconnue.")
    try: p=s.Poly(lhs-rhs,x)
    except s.PolynomialError: raise ValueError("Cette méthode est réservée aux polynômes de degré 0, 1 ou 2.")
    if any(coef.is_real is not True or coef.is_finite is not True for coef in p.all_coeffs()): raise ValueError("Coefficients réels et finis requis.")
    steps=[f"Équation : {lhs} = {rhs}.",f"Regrouper : {p.as_expr()} = 0."]
    hints=["Ramener tous les termes dans le membre de gauche."]
    if p.is_zero: return lesson("Tous les réels",steps+["Identité 0 = 0."],hints)
    if p.degree()==0: return lesson(s.EmptySet,steps+["Constante non nulle : aucune solution."],hints)
    if p.degree()==1:
        a,b=p.all_coeffs()
        roots=[-b/a]
        steps += [f"Isoler le terme en {x} : {a} × {x} = {-b}.",f"Diviser par {a} (non nul)."]
        hints += ["Isoler le terme contenant l'inconnue, puis diviser par son coefficient."]
    elif p.degree()==2:
        a,b,c=p.all_coeffs();d=s.simplify(b*b-4*a*c)
        if d.is_real is not True: raise ValueError("Coefficients réels requis.")
        steps += [f"a = {a}, b = {b}, c = {c}.",f"Δ = b² − 4ac = ({b})² − 4 × ({a}) × ({c}) = {d}."]
        hints += ["Identifier a, b et c.","Calculer le discriminant et étudier son signe."]
        if d<0: roots=[];steps.append("Δ < 0 : aucune solution réelle.")
        elif d==0: roots=[-b/(2*a)];steps.append("Δ = 0 : racine double −b/(2a).")
        else: roots=[s.simplify((-b-s.sqrt(d))/(2*a)),s.simplify((-b+s.sqrt(d))/(2*a))];steps.append("Δ > 0 : x = (−b ± √Δ)/(2a).")
    else: raise ValueError("Degré supérieur à 2 : utiliser solve pour le calcul général.")
    roots=[s.simplify(r) for r in roots]
    checks=[f"Pour {x} = {r}, différence gauche − droite = {s.simplify((lhs-rhs).subs(x,r))}." for r in roots]
    return lesson(s.FiniteSet(*roots),steps+["Ensemble des solutions réelles : "+str(s.FiniteSet(*roots))+"."],hints,checks)

def deriver_detail(f,x):
    if not isinstance(x,s.Symbol) or not isinstance(f,s.Expr) or f.free_symbols-{x}: raise ValueError("Expression à une variable.")
    steps=[]
    def walk(g,depth=0):
        if depth>20 or len(steps)>100: raise ValueError("Expression trop complexe pour cette méthode.")
        if not g.has(x): steps.append(f"{g} est constant : dérivée 0.");return s.S.Zero
        if g==x: steps.append(f"({x})′ = 1.");return s.S.One
        if g.is_Add:
            steps.append(f"Somme {g} : dériver chaque terme.");return sum(walk(a,depth+1) for a in g.args)
        if g.is_Mul:
            steps.append(f"Produit {g} : règle du produit, chaque facteur dérivé à son tour.")
            return sum(walk(a,depth+1)*s.prod(b for j,b in enumerate(g.args) if i!=j) for i,a in enumerate(g.args))
        if g.is_Pow and not g.exp.has(x):
            u,n=g.args;steps.append(f"Puissance {g} : (u^n)′ = n u^(n−1) u′ sur son domaine de dérivabilité.")
            return n*u**(n-1)*walk(u,depth+1)
        if g.func in (s.sin,s.cos,s.exp,s.log,s.tan):
            u=g.args[0]; outer={s.sin:s.cos(u),s.cos:-s.sin(u),s.exp:s.exp(u),s.log:1/u,s.tan:1/s.cos(u)**2}
            steps.append(f"Composition {g} : dérivée extérieure multipliée par u′.")
            return outer[g.func]*walk(u,depth+1)
        raise ValueError("Règle pédagogique non disponible pour "+str(g)+". Utiliser derivative.")
    value=s.simplify(walk(f)); residual=s.simplify(value-s.diff(f,x))
    return lesson(value,steps+[f"Rassembler et simplifier : {value}."],["Identifier la structure : somme, produit, puissance ou composition.","Appliquer la règle correspondante aux sous-expressions."],[f"Comparaison avec la dérivée symbolique : différence = {residual}."])

def primitive_detail(f,x):
    if not isinstance(x,s.Symbol) or not isinstance(f,s.Expr) or f.free_symbols-{x}: raise ValueError("Expression à une variable.")
    try: p=s.Poly(f,x)
    except s.PolynomialError: raise ValueError("Méthode détaillée limitée aux polynômes ; utiliser integrate sinon.")
    steps=["Intégrer chaque monôme séparément."]
    value=s.S.Zero
    for (n,),a in p.terms():
        term=a*x**(n+1)/(n+1);value+=term
        steps.append(f"Pour {a*x**n}, une primitive est {term} (exposant augmenté de 1 et division par {n+1}).")
    return lesson(value,steps+["Ajouter une constante arbitraire C pour obtenir toutes les primitives."],["Décomposer le polynôme en monômes.","Utiliser ∫xⁿ dx = xⁿ⁺¹/(n+1) + C."],[f"F′ − f = {s.simplify(s.diff(value,x)-f)}."])

def systeme_detail(matrix,values):
    if not isinstance(matrix,list) or not isinstance(values,list) or not 1<=len(matrix)==len(values)<=5 or any(not isinstance(row,list) or len(row)!=len(matrix) for row in matrix):
        raise ValueError("Matrice carrée de 1 à 5 inconnues et second membre.")
    for v in [v for row in matrix for v in row]+values: real(v,"coefficient")
    a=s.Matrix(matrix);b=s.Matrix(values);m=a.row_join(b);n=a.rows
    steps=["Construire la matrice augmentée [A|b] : "+str(m)+"."];pivot=0
    for col in range(n):
        pos=next((i for i in range(pivot,n) if m[i,col]!=0),None)
        if pos is None: continue
        if pos!=pivot: m.row_swap(pos,pivot);steps.append(f"Échanger L{pos+1} et L{pivot+1}.")
        v=m[pivot,col]
        if v!=1: m.row_op(pivot,lambda x,j:x/v);steps.append(f"Diviser L{pivot+1} par {v}.")
        for i in range(n):
            if i==pivot: continue
            v=m[i,col]
            if v!=0: m.row_op(i,lambda x,j:x-v*m[pivot,j]);steps.append(f"L{i+1} ← L{i+1} − ({v})L{pivot+1}.")
        pivot+=1
    steps.append("Matrice finale : "+str(m)+".")
    hints=["Écrire la matrice augmentée.","Choisir un pivot non nul, le normaliser, puis éliminer les autres coefficients de sa colonne."]
    if any(all(m[i,j]==0 for j in range(n)) and m[i,n]!=0 for i in range(n)): return lesson("Aucune solution",steps+["Une ligne impose 0 = constante non nulle."],hints)
    if pivot<n: return lesson("Infinité de solutions",steps+["Au moins une variable libre ; utiliser solve pour la paramétrisation."],hints)
    x=m[:,n];return lesson(x,steps,hints,[f"Résidu Ax−b = {a*x-b}."])

def verifier(expr,answer,x=None):
    if not isinstance(expr,s.Expr) or not isinstance(answer,s.Expr): raise ValueError("Deux expressions mathématiques attendues.")
    if x is None:
        residual=s.simplify(expr-answer)
        if residual==0: status="Équivalence symbolique sur le domaine commun"
        elif not residual.free_symbols and residual.is_zero is False: status="Résultats différents"
        else: status="Équivalence non démontrée"
        return lesson(status,[f"Différence simplifiée : {residual}.","Ce contrôle ne garantit pas l'égalité des domaines de définition."],["Calculer et simplifier la différence."])
    if not isinstance(x,s.Symbol): raise ValueError("Variable attendue.")
    residual=s.simplify(expr.subs(x,answer))
    status="Candidat vérifié" if residual==0 else "Candidat non solution" if residual.is_zero is False else "Vérification indéterminée"
    return lesson(status,[f"Substituer {x} = {answer} dans l’expression supposée égale à zéro.",f"Résidu : {residual}."],["Remplacer l'inconnue par le résultat proposé."],["Un candidat vérifié ne prouve pas que toutes les solutions ont été trouvées."])

def formule(name,target,values):
    catalogue={
        "ohm":("U=R*I",{"U":"V","R":"ohm","I":"A"}),
        "newton":("F=m*a",{"F":"N","m":"kg","a":"m/s^2"}),
        "cinetique":("E=m*v^2/2",{"E":"J","m":"kg","v":"m/s"}),
        "concentration":("C=n/V",{"C":"mol/L","n":"mol","V":"L"}),
        "dilution":("C1*V1=C2*V2",{"C1":"mol/L","V1":"L","C2":"mol/L","V2":"L"}),
        "onde":("v=f*lam",{"v":"m/s","f":"Hz","lam":"m"}),
        "debit_cardiaque":("Q=FC*VES/1000",{"Q":"L/min","FC":"1/min","VES":"mL"})
    }
    if not isinstance(name,str) or name not in catalogue or not isinstance(target,str): raise ValueError("Formule : "+", ".join(catalogue)+".")
    equation,units=catalogue[name]
    if target not in units or not isinstance(values,list) or len(values)!=len(units)-1: raise ValueError("Fournir la cible et les valeurs des autres variables dans l’ordre : "+", ".join(units)+".")
    # Les symboles locaux ne sont pas confondus avec les constantes du moteur.
    sy={k:s.Symbol(k,real=True) for k in units};left,right=equation.split("=")
    a=s.sympify(left.replace("^","**"),locals=sy);b=s.sympify(right.replace("^","**"),locals=sy)
    others=[k for k in units if k!=target]
    for k,v in zip(others,values):
        real(v,k)
        if k not in ("U","I","F","a") and v<0: raise ValueError("Valeur négative interdite pour "+k+".")
        if k in ("R","m","V","V1","V2","f","lam") and v==0: raise ValueError("Valeur strictement positive pour "+k+".")
    subs={sy[k]:v for k,v in zip(others,values)}
    isolated=s.solve(a-b,sy[target])
    residual=(a-b).subs(subs)
    if residual.has(s.zoo,s.nan,s.oo,-s.oo): raise ValueError("Données hors domaine.")
    roots=s.solve(residual,sy[target])
    roots=[r for r in roots if r.is_real is True and r.is_finite is True and (target in ("U","I","F","a") or r>=0) and (target not in ("R","m","V","V1","V2","f","lam") or r>0) and s.simplify(residual.subs(sy[target],r))==0]
    if not roots: raise ValueError("Pas de solution unique admissible ou données dégénérées.")
    steps=[f"Relation choisie : {equation}.","Données : "+", ".join(f"{k} = {v} {units[k]}" for k,v in zip(others,values))+".",f"Isoler {target} : {isolated}.",f"Substituer les données et calculer : {roots}."]
    return lesson(roots[0] if len(roots)==1 else s.FiniteSet(*roots),steps,["Identifier la grandeur cherchée et les unités.","Isoler la grandeur dans la relation avant de remplacer les données."],[f"Résidu de la relation pour chaque solution : {[s.simplify(residual.subs(sy[target],r)) for r in roots]}."],units[target])



def resoudre_reel(lhs,rhs,x):
    if not isinstance(x,s.Symbol) or not isinstance(lhs,s.Expr) or not isinstance(rhs,s.Expr) or (lhs.free_symbols|rhs.free_symbols)-{x}:
        raise ValueError("Équation à une inconnue réelle attendue.")
    try:
        p=s.Poly(lhs-rhs,x)
        if p.is_zero or p.degree()<=2:
            return resoudre_poly(lhs,rhs,x)
    except s.PolynomialError:
        pass
    roots=s.solveset(lhs-rhs,x,domain=s.S.Reals)
    return lesson(roots,["Résoudre l'équation sur les réels avec SymPy.","Un ensemble conditionnel indique que le moteur n'a pas trouvé de forme explicite."],["Regrouper les termes dans un membre."],["Attention : le domaine de définition initial peut avoir été modifié par simplification."])

def derive_fr(expr,x):
    if not isinstance(x,s.Symbol) or not isinstance(expr,s.Expr) or expr.free_symbols-{x}: raise ValueError("Expression à une variable attendue.")
    try: return deriver_detail(expr,x)
    except ValueError:
        return result(s.diff(expr,x),["Dérivation symbolique ; étapes détaillées non disponibles pour cette expression."])

def primitive_fr(expr,x):
    if not isinstance(x,s.Symbol) or not isinstance(expr,s.Expr) or expr.free_symbols-{x}: raise ValueError("Expression à une variable attendue.")
    try: return primitive_detail(expr,x)
    except ValueError:
        value=s.integrate(expr,x)
        return result(value,["Intégration symbolique ; ajouter une constante si une primitive explicite a été trouvée."])



# Algèbre et analyse avancées. Les calculs restent exacts quand SymPy le permet.
def univariate(expr,x):
    if not isinstance(x,s.Symbol) or not isinstance(expr,s.Expr) or expr.free_symbols-{x}:
        raise ValueError("Expression à une seule variable symbolique.")
    # Les hypothèses réelles sont locales : les autres modules conservent leurs symboles.
    t=s.Dummy("x",real=True)
    return expr.subs(x,t),t

def inegalite(lhs,op,rhs,x):
    f,t=univariate(lhs-rhs,x)
    operators={"<":s.Lt,"<=":s.Le,">":s.Gt,">=":s.Ge,"!=":s.Ne}
    if op not in operators: raise ValueError("Opérateur : <, <=, >, >= ou !=.")
    relation=operators[op](f,0)
    if relation==s.true: sol=s.S.Reals
    elif relation==s.false: sol=s.EmptySet
    else: sol=s.solve_univariate_inequality(relation,t,relational=False)
    return result(sol,[f"Ramener les termes : {lhs-rhs} {op} 0.","Résoudre sur les réels avec SymPy.","Les restrictions supprimées par simplification de la saisie doivent être vérifiées séparément."])

def domaine(expr,x):
    f,t=univariate(expr,x)
    dom=s.calculus.util.continuous_domain(f,t,s.S.Reals)
    return result(dom,["Domaine réel de continuité de l'expression interprétée.","Pour conserver les exclusions d'une fraction simplifiable, utiliser domaine_fraction(num,den,x)."])

def domaine_fraction(num,den,x):
    a,t=univariate(num,x)
    if not isinstance(den,s.Expr) or den.free_symbols-{x}: raise ValueError("Dénominateur à une variable attendu.")
    b=den.subs(x,t)
    if b==0: raise ValueError("Dénominateur non nul attendu.")
    domain=s.Intersection(s.calculus.util.continuous_domain(a,t,s.S.Reals),s.calculus.util.continuous_domain(b,t,s.S.Reals))
    excluded=s.solveset(b,t,domain=s.S.Reals)
    return result(domain-excluded,["Déterminer les domaines du numérateur et du dénominateur.","Exclure les zéros du dénominateur avant simplification : "+str(excluded)+"."])

def complexe(z):
    if not isinstance(z,s.Expr) or z.free_symbols or z.is_finite is not True: raise ValueError("Nombre complexe fini sans variable.")
    a,b=s.simplify(s.re(z)),s.simplify(s.im(z));r=s.simplify(s.Abs(z))
    out=result(z,["Forme algébrique : a + ib.","Module : √(a² + b²).","Argument principal dans ]−π,π], non défini si z = 0."])
    out["table"]={"headers":["Grandeur","Valeur exacte"],"rows":[["Partie réelle",str(a)],["Partie imaginaire",str(b)],["Module",str(r)],["Argument (rad)",str(s.arg(z)) if z!=0 else "Non défini"],["Conjugué",str(s.conjugate(z))],["Forme polaire",str(r)+" × exp(i × "+str(s.arg(z))+")" if z!=0 else "0"]]}
    return out

def racines_complexes(z,n):
    if not isinstance(z,s.Expr) or z.free_symbols or z.is_finite is not True or n.is_Integer is not True or not 1<=n<=20: raise ValueError("Nombre complexe fini et degré entier de 1 à 20.")
    if z==0:return result(s.FiniteSet(0),["Seule racine de zéro : zéro."])
    roots=[s.simplify(s.Abs(z)**(1/n)*s.exp(s.I*(s.arg(z)+2*s.pi*k)/n)) for k in range(int(n))]
    return result(s.FiniteSet(*roots),["Formule de Moivre : r^(1/n) exp(i(θ+2kπ)/n).",f"k de 0 à {n-1}."])

def division_poly(a,b,x):
    a0,t=univariate(a,x)
    if not isinstance(b,s.Expr) or b.free_symbols-{x} or b==0: raise ValueError("Diviseur polynomial non nul.")
    p,q=s.Poly(a0,t),s.Poly(b.subs(x,t),t)
    if max(p.degree(),q.degree())>100: raise ValueError("Degré maximal 100.")
    quo,rem=s.div(p,q)
    u,v=quo.as_expr().subs(t,x),rem.as_expr().subs(t,x)
    out=result(u,["Division euclidienne A = BQ + R.",f"Reste : {v}.",f"Contrôle A − BQ − R = {s.simplify(a-b*u-v)}."])
    out["table"]={"headers":["Quotient","Reste"],"rows":[[str(u),str(v)]]}
    return out

def fractions_partielles(f,x):
    a,t=univariate(f,x)
    if not a.is_rational_function(t): raise ValueError("Fraction rationnelle attendue.")
    value=s.apart(a,t).subs(t,x)
    return result(value,["Décomposition en éléments simples sur le corps des coefficients.","Contrôle de la différence : "+str(s.simplify(f-value))+". Les exclusions initiales restent à vérifier."])

def poly_racines(f,x):
    a,t=univariate(f,x);p=s.Poly(a,t)
    if p.is_zero or p.degree()>12: raise ValueError("Polynôme non nul de degré au plus 12.")
    roots=p.all_roots(multiple=False)
    out=result(s.FiniteSet(*(r for r,m in roots)),["Racines complexes exactes, avec RootOf si nécessaire.","La multiplicité totale est égale au degré."])
    out["table"]={"headers":["Racine","Multiplicité","Approximation"],"rows":[[str(r),str(m),str(s.N(r,8))] for r,m in roots]}
    return out

def matrice_bornee(a,square=False):
    if isinstance(a,list):
        if not a or not all(isinstance(row,list) for row in a) or not a[0] or len(a)>6 or len(a[0])>6 or any(len(row)!=len(a[0]) for row in a): raise ValueError("Matrice rectangulaire de taille maximale 6 × 6.")
        a=s.Matrix(a)
    if not isinstance(a,s.MatrixBase) or not 1<=a.rows<=6 or not 1<=a.cols<=6 or (square and a.rows!=a.cols): raise ValueError("Matrice compatible de taille maximale 6 × 6.")
    return a

def rang(a):
    a=matrice_bornee(a);r,p=a.rref()
    return result(len(p),["Rang = nombre de pivots de la forme échelonnée réduite.", "Matrice réduite : "+str(r)])

def echelon(a):
    a=matrice_bornee(a);r,p=a.rref()
    return result(r,["Élimination de Gauss-Jordan.","Colonnes pivots (numérotation à partir de 1) : "+str([i+1 for i in p])])

def valeurs_propres(a):
    a=matrice_bornee(a,True)
    if a.rows>4 or any(v.free_symbols for v in a): raise ValueError("Matrice numérique carrée de taille maximale 4 × 4.")
    values=a.eigenvals()
    out=result(s.FiniteSet(*values),["Les valeurs propres sont les racines du polynôme caractéristique.","Les multiplicités algébriques sont indiquées dans le tableau."])
    out["table"]={"headers":["Valeur propre","Multiplicité"],"rows":[[str(v),str(m)] for v,m in values.items()]}
    return out

def diagonalisation(a):
    a=matrice_bornee(a,True)
    if a.rows>4 or any(v.free_symbols for v in a): raise ValueError("Matrice numérique carrée de taille maximale 4 × 4.")
    if not a.is_diagonalizable(): return result("Non diagonalisable sur les complexes",["Il n'existe pas de base complète de vecteurs propres."])
    p,d=a.diagonalize()
    residual=(a*p-p*d).applyfunc(s.simplify)
    out=result(d,["A = PDP⁻¹, sur les complexes.","P = "+str(p),"Contrôle AP − PD = "+str(residual)])
    out["table"]={"headers":["Matrice","Valeur"],"rows":[["P",str(p)],["D",str(d)]]}
    return out

def serie_infinie(f,k,start):
    if not isinstance(k,s.Symbol) or not isinstance(f,s.Expr) or f.free_symbols-{k} or start.is_Integer is not True: raise ValueError("Série à indice entier et sans autre paramètre.")
    total=s.Sum(f,(k,start,s.oo))
    try: conv=total.is_convergent()
    except (NotImplementedError,ValueError): conv=None
    if conv is None:return result("Convergence indéterminée",["SymPy n'a pas établi la convergence."])
    if conv==s.false:return result("Divergente",["Le critère symbolique n'établit pas de somme finie."])
    return result(total.doit(),["Série convergente selon le test symbolique de SymPy.","Somme exacte lorsqu'une forme fermée est trouvée."])

def variations(num,den,x):
    a,t=univariate(num,x)
    if not isinstance(den,s.Expr) or den.free_symbols-{x}: raise ValueError("Dénominateur polynomial attendu.")
    b=den.subs(x,t)
    p,q=s.Poly(a,t),s.Poly(b,t)
    if q.is_zero or max(p.degree(),q.degree())>8 or any(c.is_Rational is not True for c in p.all_coeffs()+q.all_coeffs()): raise ValueError("Fraction de polynômes à coefficients rationnels, degré maximal 8, dénominateur non nul.")
    f=s.cancel(a/b);d=s.factor(s.diff(f,t));dp=s.fraction(d)[0]
    poles=q.real_roots()
    critical=[] if d==0 else s.Poly(dp,t).real_roots()
    critical=[v for v in critical if all(v!=z for z in poles)]
    cuts=sorted(set(poles+critical),key=lambda v:v.evalf(40))
    bounds=[-s.oo]+cuts+[s.oo]
    rows=[]
    def limit_text(v,direction):
        return str(s.limit(f,t,v,dir=direction))
    for l,r in zip(bounds,bounds[1:]):
        sample=(r-1 if l==-s.oo else l+1 if r==s.oo else (l+r)/2) if not (l==-s.oo and r==s.oo) else s.S.Zero
        sign=s.sign(d.subs(t,sample))
        trend={s.S.One:"Croissante",s.S.NegativeOne:"Décroissante",s.S.Zero:"Constante"}.get(sign,"Signe indéterminé")
        rows.append([f"]{l}, {r}[",str(sign),trend,limit_text(l,"+"),limit_text(r,"-")])
    out=result(d.subs(t,x),["Étude de la fraction num/den sur les réels.","Exclusions du dénominateur d'origine : "+str(s.FiniteSet(*poles))+".","Les intervalles sont séparés aux zéros de la dérivée et aux points exclus.","Les limites sont calculées sur chaque intervalle ouvert."])
    out["table"]={"headers":["Intervalle","Signe de f′","Variation","Limite à gauche","Limite à droite"],"rows":rows}
    return out



# Analyse numérique et statistiques, modèles explicitement bornés.
def data_vector(values,minimum=1):
    if not isinstance(values,list) or not minimum<=len(values)<=200: raise ValueError(f"Liste de {minimum} à 200 valeurs.")
    for v in values: real(v,"donnée")
    return values

def paired_data(xs,ys,minimum=2):
    data_vector(xs,minimum);data_vector(ys,minimum)
    if len(xs)!=len(ys): raise ValueError("Listes de même taille.")
    return len(xs)

def quantile(values,p):
    data_vector(values);probability(p)
    ordered=sorted(values);i=p*(len(ordered)-1);j=int(s.floor(i));a=i-j
    return (1-a)*ordered[j]+a*ordered[min(j+1,len(ordered)-1)]

def descriptives(values):
    data_vector(values);n=len(values);mean=sum(values)/n
    ss=sum((v-mean)**2 for v in values);q1,med,q3=[quantile(values,p) for p in (s.Rational(1,4),s.Rational(1,2),s.Rational(3,4))]
    out=result(mean,["Quartiles par interpolation linéaire de rang (n−1)p (type 7).","Variance empirique descriptive : division par n ; variance corrigée : n−1."])
    rows=[["Effectif",str(n)],["Minimum",str(min(values))],["Q1",str(q1)],["Médiane",str(med)],["Q3",str(q3)],["Maximum",str(max(values))],["Moyenne",str(mean)],["Variance descriptive",str(ss/n)],["Écart-type descriptif",str(s.sqrt(ss/n))],["Variance corrigée",str(ss/(n-1)) if n>1 else "Non définie"],["Écart interquartile",str(q3-q1)]]
    out["table"]={"headers":["Indicateur","Valeur"],"rows":rows}
    return out

def correlation(xs,ys):
    n=paired_data(xs,ys);mx,my=sum(xs)/n,sum(ys)/n
    xx=sum((v-mx)**2 for v in xs);yy=sum((v-my)**2 for v in ys)
    if xx==0 or yy==0: raise ValueError("Corrélation indéfinie : série constante.")
    xy=sum((a-mx)*(b-my) for a,b in zip(xs,ys))
    return result(s.simplify(xy/s.sqrt(xx*yy)),["Coefficient de Pearson : covariance normalisée par les écarts-types.","Une corrélation ne prouve pas une causalité."])

def regression(xs,ys,degree=s.S.One):
    n=paired_data(xs,ys)
    if degree.is_Integer is not True or not 1<=degree<=5 or len(set(xs))<=degree: raise ValueError("Degré entier de 1 à 5 et au moins degré+1 abscisses distinctes.")
    degree=int(degree);x=s.Symbol("x")
    # Centrage-réduction de l'axe des x avant les moindres carrés.
    center=sum(xs)/n;scale=max(abs(v-center) for v in xs)
    z=[(v-center)/scale for v in xs]
    a=s.Matrix([[v**j for j in range(degree+1)] for v in z]);b=s.Matrix(ys)
    coefs=(a.T*a).inv()*a.T*b
    model=s.expand(sum(coefs[j]*((x-center)/scale)**j for j in range(degree+1)))
    fitted=[s.simplify(model.subs(x,v)) for v in xs]
    residuals=[v-w for v,w in zip(ys,fitted)];rss=sum(v*v for v in residuals)
    mean=sum(ys)/n;tss=sum((v-mean)**2 for v in ys)
    out=result(model,["Moindres carrés : minimiser la somme des résidus au carré.","Ajustement sur les données fournies, extrapolation non garantie."])
    out["table"]={"headers":["x","y observé","y ajusté","Résidu"],"rows":[[str(v),str(w),str(y),str(r)] for v,w,y,r in zip(xs,ys,fitted,residuals)]}
    out["steps"] += [f"Somme des carrés résiduels : {rss}.",f"R² : {s.simplify(1-rss/tss) if tss!=0 else 'Non défini (série constante)'}.",f"RMSE : {s.sqrt(rss/n)}."]
    lo,hi=float(min(xs)),float(max(xs))
    if -1e8<=lo<hi<=1e8 and all(abs(v)<=1e12 for v in ys):
        out["curves"]=[{"label":"Ajustement","points":sample_curve(model,x,lo,hi)}]
        out["scatter"]=[[float(v),float(w)] for v,w in zip(xs,ys)]
    return out

def normal_cdf(value,mean=s.S.Zero,sigma=s.S.One):
    real(value,"x");real(mean,"moyenne");positive(sigma,"écart-type")
    return result(s.N((1+s.erf((value-mean)/(sigma*s.sqrt(2))))/2,15),["P(X ≤ x), loi normale de moyenne μ et écart-type σ."])

def normal_interval(a,b,mean=s.S.Zero,sigma=s.S.One):
    real(a,"borne");real(b,"borne");real(mean,"moyenne");positive(sigma,"écart-type")
    if a>b: raise ValueError("Bornes croissantes attendues.")
    return result(s.N((s.erf((b-mean)/(sigma*s.sqrt(2)))-s.erf((a-mean)/(sigma*s.sqrt(2))))/2,15),["P(a ≤ X ≤ b) = F(b) − F(a)."])

def normal_quantile(p,mean=s.S.Zero,sigma=s.S.One):
    probability(p);real(mean,"moyenne");positive(sigma,"écart-type")
    if not 0<p<1: raise ValueError("Probabilité strictement comprise entre 0 et 1.")
    return result(s.N(mean+sigma*s.sqrt(2)*s.erfinv(2*p-1),15),["Quantile : F⁻¹(p) de la loi normale."])

def poisson(lam,k):
    nonnegative(lam,"lambda")
    if k.is_Integer is not True or not 0<=k<=10000: raise ValueError("k entier de 0 à 10000.")
    value=s.S.One if lam==0 and k==0 else s.exp(-lam)*lam**k/s.factorial(k)
    return result(s.N(value,15),["P(X=k) = exp(−λ) λ^k/k! ; loi de Poisson."])

def binomiale_cdf(n,p,k):
    probability(p)
    if n.is_Integer is not True or k.is_Integer is not True or not 0<=k<=n<=1000: raise ValueError("Entiers 0 ≤ k ≤ n ≤ 1000.")
    value=sum(s.binomial(n,i)*p**i*(1-p)**(n-i) for i in range(int(k)+1))
    return result(value,["P(X ≤ k) = somme des probabilités binomiales de 0 à k."])

def exponentielle(lam,t):
    positive(lam,"lambda");nonnegative(t,"temps")
    return result(s.N(1-s.exp(-lam*t),15),["P(X ≤ t) = 1 − exp(−λt), loi exponentielle."])

def student_cdf(t,df):
    # mpmath est déjà une dépendance de SymPy.
    import mpmath as mp
    with mp.workdps(35):
        x=mp.mpf(str(s.N(t,35)));v=mp.mpf(int(df))
        q=mp.betainc(v/2,mp.mpf("0.5"),0,v/(v+x*x),regularized=True)/2
        return float(1-q if x>=0 else q)

def student_quantile(p,df):
    lo,hi=-1.,1.
    while student_cdf(hi,df)<p:
        hi*=2
        if hi>1e8: raise ValueError("Quantile hors limites.")
    while student_cdf(lo,df)>p:
        lo*=2
        if lo< -1e8: raise ValueError("Quantile hors limites.")
    for _ in range(70):
        mid=(lo+hi)/2
        if student_cdf(mid,df)<p:lo=mid
        else:hi=mid
    return (lo+hi)/2

def sample_mean_se(values):
    data_vector(values,2);n=len(values);mean=sum(values)/n
    variance=sum((v-mean)**2 for v in values)/(n-1)
    if variance==0: raise ValueError("Variance nulle : inférence de Student non applicable.")
    return n,mean,s.sqrt(variance/n)

def ic_moyenne(values,confidence=s.Rational(95,100)):
    probability(confidence)
    if not s.Rational(1,2)<=confidence<=s.Rational(999,1000): raise ValueError("Confiance entre 50 % et 99,9 %.")
    n,mean,se=sample_mean_se(values);q=student_quantile((1+float(confidence))/2,n-1)
    margin=q*float(se);lo,hi=float(mean)-margin,float(mean)+margin
    return result(s.Interval(s.Float(lo,12),s.Float(hi,12)),["Intervalle de Student bilatéral : moyenne ± t × s/√n.",f"Degrés de liberté : {n-1}.","Échantillon indépendant, population normale ou approximation pour un grand échantillon."])

def ic_proportion(k,n,confidence=s.Rational(95,100)):
    probability(confidence)
    if n.is_Integer is not True or k.is_Integer is not True or not 0<=k<=n or n<1 or not s.Rational(1,2)<=confidence<=s.Rational(999,1000): raise ValueError("Effectifs valides et confiance entre 50 % et 99,9 %.")
    p=k/n;z=s.sqrt(2)*s.erfinv(confidence);d=1+z*z/n
    center=(p+z*z/(2*n))/d;half=z*s.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return result(s.Interval(max(s.S.Zero,s.N(center-half,12)),min(s.S.One,s.N(center+half,12))),["Intervalle de Wilson bilatéral pour une proportion binomiale.","Observations indépendantes et probabilité commune."])

def test_student(values,mu,alpha=s.Rational(5,100)):
    real(mu,"moyenne de référence");probability(alpha)
    if not 0<alpha<1: raise ValueError("Seuil strictement entre 0 et 1.")
    n,mean,se=sample_mean_se(values);t=(mean-mu)/se;p=2*student_cdf(-abs(t),n-1)
    out=result(s.Float(p,12),["Test t bilatéral à un échantillon, H₀ : μ = μ₀.",f"Statistique t = {s.N(t,10)} ; ddl = {n-1}.","Rejet de H₀ au seuil choisi." if p<float(alpha) else "H₀ non rejetée au seuil choisi.","Échantillon indépendant, normalité ou approximation asymptotique. Ne pas rejeter H₀ ne prouve pas qu'elle est vraie."])
    return out

def numeric_callable(expr,x):
    import math
    univariate(expr,x)
    fn=s.lambdify(x,expr,modules=["math"])
    def evaluate(v):
        try: y=float(fn(v))
        except (ValueError,TypeError,OverflowError,ZeroDivisionError): raise ValueError("Fonction non réelle ou non définie au point évalué.")
        if not math.isfinite(y): raise ValueError("Fonction non finie.")
        return y
    return evaluate

def numeric_tol(tol):
    positive(tol,"tolérance")
    if not 1e-14<=float(tol)<=.1: raise ValueError("Tolérance entre 1e-14 et 0,1.")
    return float(tol)

def newton_num(expr,x,x0,tol=s.Rational(1,10**9)):
    f=numeric_callable(expr,x);df=numeric_callable(s.diff(expr,x),x);v=float(real(x0,"point initial"));eps=numeric_tol(tol)
    rows=[]
    for i in range(100):
        fv=f(v);rows.append([str(i),f"{v:.14g}",f"{fv:.6g}"])
        if abs(fv)<=eps: break
        slope=df(v)
        if abs(slope)<1e-15: raise ValueError("Newton interrompu : dérivée trop proche de zéro.")
        vnext=v-fv/slope
        if vnext==v or not -1e12<vnext<1e12: raise ValueError("Newton interrompu : stagnation ou divergence.")
        v=vnext
    else: raise ValueError("Newton : convergence non atteinte en 100 itérations.")
    out=result(s.Float(v,14),["xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ).",f"Résidu absolu : {abs(fv):.6g}.","Convergence locale seulement ; résidu faible ne garantit pas l'erreur sur la racine."])
    out["table"]={"headers":["Itération","x","f(x)"],"rows":rows}
    return out

def dichotomie(expr,x,a,b,tol=s.Rational(1,10**9)):
    f=numeric_callable(expr,x);lo,hi=graph_bounds(a,b);eps=numeric_tol(tol)
    actual,t=univariate(expr,x)
    interval=s.Interval(a,b)
    if interval.is_subset(s.calculus.util.continuous_domain(actual,t,s.S.Reals)) is not True: raise ValueError("Continuité non établie sur l'intervalle.")
    fl,fh=f(lo),f(hi);rows=[]
    if fl==0:hi=lo
    elif fh==0:lo=hi
    elif (fl>0)==(fh>0): raise ValueError("Les bornes doivent encadrer un changement de signe.")
    for i in range(200):
        mid=(lo+hi)/2;fm=f(mid);rows.append([str(i),f"{lo:.12g}",f"{hi:.12g}",f"{mid:.12g}",f"{fm:.6g}"])
        if fm==0:lo=hi=mid;break
        if (hi-lo)/2<=eps:break
        if mid in (lo,hi):raise ValueError("Précision machine atteinte.")
        if (fl>0)==(fm>0):lo,fl=mid,fm
        else:hi,fh=mid,fm
    else: raise ValueError("Dichotomie non convergée.")
    out=result(s.Float(mid,14),["Diviser l'intervalle en deux et conserver le changement de signe.",f"Demi-largeur finale : {(hi-lo)/2:.6g}.",f"Résidu : {abs(fm):.6g}.","Sous continuité et calcul exact, l'intervalle encadre une racine ; les arrondis numériques ne sont pas certifiés."])
    out["table"]={"headers":["Itération","a","b","Milieu","f(m)"],"rows":rows}
    return out

def integrale_num(expr,x,a,b,n=s.Integer(100)):
    f=numeric_callable(expr,x);lo,hi=graph_bounds(a,b)
    if n.is_Integer is not True or not 2<=n<=10000 or n%2: raise ValueError("Nombre pair de subdivisions de 2 à 10000.")
    n=int(n);actual,t=univariate(expr,x)
    if s.Interval(a,b).is_subset(s.calculus.util.continuous_domain(actual,t,s.S.Reals)) is not True: raise ValueError("Continuité non établie sur l'intervalle.")
    import math
    def simpson(k):
        h=(hi-lo)/k
        return h/3*math.fsum([f(lo),f(hi)]+[(4 if i%2 else 2)*f(lo+i*h) for i in range(1,k)])
    coarse,fine=simpson(n),simpson(2*n)
    return result(s.Float(fine,15),["Règle de Simpson composite : pas h, poids 1,4,2,…,4,1.",f"Approximation avec {n} subdivisions : {coarse:.12g}.",f"Avec {2*n} subdivisions : {fine:.12g}.",f"Indicateur d'erreur |I₂ₙ−Iₙ|/15 : {abs(fine-coarse)/15:.6g} ; non garanti sans hypothèses de régularité."])



# Calcul multivariable et équations différentielles.
def variables_multi(variables,minimum=1,maximum=4):
    if not isinstance(variables,list) or not minimum<=len(variables)<=maximum or any(not isinstance(v,s.Symbol) for v in variables) or len(set(variables))!=len(variables):
        raise ValueError(f"Liste de {minimum} à {maximum} variables symboliques distinctes.")
    return variables

def scalar_multi(expr,variables):
    if not isinstance(expr,s.Expr) or expr.free_symbols-set(variables): raise ValueError("Expression scalaire : préciser toutes les variables.")
    return expr

def vector_multi(expressions,variables,minimum=1,maximum=4):
    if not isinstance(expressions,list) or not minimum<=len(expressions)<=maximum: raise ValueError("Liste de composantes de taille compatible.")
    return [scalar_multi(f,variables) for f in expressions]

def partielle(expr,x,n=s.S.One):
    if not isinstance(x,s.Symbol) or not isinstance(expr,s.Expr) or n.is_Integer is not True or not 1<=n<=8: raise ValueError("Variable symbolique et ordre entier de 1 à 8.")
    return result(s.diff(expr,x,int(n)),[f"Dériver {n} fois par rapport à {x}, les autres variables étant constantes."])

def gradient(expr,variables):
    vs=variables_multi(variables);scalar_multi(expr,vs)
    return result(s.Matrix([s.diff(expr,v) for v in vs]),["Gradient : vecteur colonne des dérivées partielles dans l'ordre des variables."])

def jacobienne(expressions,variables):
    vs=variables_multi(variables);fs=vector_multi(expressions,vs)
    return result(s.Matrix(fs).jacobian(vs),["Jᵢⱼ = ∂fᵢ/∂xⱼ ; une ligne par composante, une colonne par variable."])

def hessienne(expr,variables):
    vs=variables_multi(variables);scalar_multi(expr,vs)
    return result(s.hessian(expr,vs),["Hᵢⱼ = ∂²f/∂xᵢ∂xⱼ."])

def divergence(expressions,variables):
    vs=variables_multi(variables,2,3);fs=vector_multi(expressions,vs,len(vs),len(vs))
    return result(s.simplify(sum(s.diff(f,v) for f,v in zip(fs,vs))),["Divergence : somme des dérivées de chaque composante selon son axe. Coordonnées cartésiennes."])

def rotationnel(expressions,variables):
    vs=variables_multi(variables,3,3);a,b,c0=vector_multi(expressions,vs,3,3);x,y,z=vs
    return result(s.Matrix([s.diff(c0,y)-s.diff(b,z),s.diff(a,z)-s.diff(c0,x),s.diff(b,x)-s.diff(a,y)]),["Rotationnel d'un champ vectoriel en coordonnées cartésiennes orientées."])

def integrale_multiple(expr,variables,bounds):
    vs=variables_multi(variables,2,3);scalar_multi(expr,vs)
    if not isinstance(bounds,list) or len(bounds)!=len(vs) or any(not isinstance(b,list) or len(b)!=2 for b in bounds): raise ValueError("Une paire de bornes par variable, de l'intégrale intérieure à l'extérieure.")
    value=expr;steps=[]
    for i,(v,(a,b)) in enumerate(zip(vs,bounds)):
        for edge in (a,b): scalar_multi(edge,vs[i+1:])
        value=s.integrate(value,(v,a,b))
        steps.append(f"Intégrer selon {v}, de {a} à {b} : {value}.")
    steps.append("Intégrales itérées dans l'ordre indiqué ; vérifier la convergence et les conditions d'échange des intégrales.")
    return result(value,steps)

def points_critiques(expr,variables):
    vs=variables_multi(variables,2,2);scalar_multi(expr,vs)
    # Restriction aux polynômes réels rationnels pour éviter de présenter
    # un solveur non exhaustif de systèmes transcendants comme une preuve.
    p=s.Poly(expr,*vs)
    if p.total_degree()>4 or any(v.is_Rational is not True for v in p.coeffs()): raise ValueError("Polynôme à deux variables, coefficients rationnels, degré maximal 4.")
    grad=[s.diff(expr,v) for v in vs]
    roots=s.solve_poly_system(grad,*vs,strict=True)
    if roots is None: raise ValueError("Ensemble des points critiques non déterminé.")
    h=s.hessian(expr,vs);rows=[]
    for root in roots:
        if any(v.is_real is False for v in root):continue
        if any(v.is_real is not True for v in root): raise ValueError("Réalité d'un point critique non établie.")
        subs=dict(zip(vs,root));hv=h.subs(subs);det=s.simplify(hv.det());first=s.simplify(hv[0,0])
        kind="Minimum local strict" if det.is_positive and first.is_positive else "Maximum local strict" if det.is_positive and first.is_negative else "Point selle" if det.is_negative else "Test hessien non concluant"
        rows.append([str(tuple(root)),str(s.simplify(expr.subs(subs))),str(det),kind])
    out=result(f"{len(rows)} point(s) critique(s) réel(s) trouvé(s)",["Résoudre ∇f = 0, puis examiner le déterminant de la hessienne et sa première diagonale.","Classification locale uniquement ; un test dégénéré ne conclut pas.","Le solveur exige un ensemble fini calculable en forme exacte ; sinon le calcul est interrompu."])
    out["table"]={"headers":["Point","f","det(H)","Classification"],"rows":rows}
    return out

def edo(rhs,t,y,t0,y0):
    variables_multi([t,y],2,2);scalar_multi(rhs,[t,y]);real(t0,"temps initial");real(y0,"condition initiale")
    fn=s.Function("Y")(t)
    eq=s.Eq(s.diff(fn,t),rhs.subs(y,fn))
    solution=s.dsolve(eq,fn,ics={fn.subs(t,t0):y0})
    steps=["Équation différentielle : "+str(eq)+".",f"Condition initiale : Y({t0}) = {y0}."]
    if isinstance(solution,s.Equality) and solution.lhs==fn:
        g=solution.rhs
        steps += ["Résidu symbolique : "+str(s.simplify(s.diff(g,t)-rhs.subs(y,g)))+".","Résidu de la condition initiale : "+str(s.simplify(g.subs(t,t0)-y0))+"."]
    else:steps.append("Solution implicite ou multiple : vérifier les branches et conditions.")
    steps.append("Le domaine de validité et l'unicité ne sont pas établis automatiquement.")
    return result(solution,steps)

def edo2(a,b,forcing,t,t0,y0,dy0):
    variables_multi([t]);scalar_multi(forcing,[t])
    for v in (a,b,t0,y0,dy0):real(v,"coefficient ou condition")
    fn=s.Function("Y")(t)
    eq=s.Eq(s.diff(fn,t,2)+a*s.diff(fn,t)+b*fn,forcing)
    solution=s.dsolve(eq,fn,ics={fn.subs(t,t0):y0,s.diff(fn,t).subs(t,t0):dy0})
    steps=[f"Équation : Y″ + ({a})Y′ + ({b})Y = {forcing}.",f"Y({t0}) = {y0}, Y′({t0}) = {dy0}."]
    if isinstance(solution,s.Equality) and solution.lhs==fn:
        g=solution.rhs
        steps += ["Résidu de l'équation : "+str(s.simplify(s.diff(g,t,2)+a*s.diff(g,t)+b*g-forcing))+".","Résidus initiaux : "+str((s.simplify(g.subs(t,t0)-y0),s.simplify(s.diff(g,t).subs(t,t0)-dy0)))+"."]
    return result(solution,steps)

def ode_numeric(expressions,t,variables,t0,initial,end,n,method):
    import math
    vs=variables_multi(variables,1,4);variables_multi([t]+vs,2,5)
    fs=vector_multi(expressions,[t]+vs,len(vs),len(vs))
    if not isinstance(initial,list) or len(initial)!=len(vs):raise ValueError("Une valeur initiale par composante.")
    if n.is_Integer is not True or not 1<=n<=2000:raise ValueError("Nombre de pas entier de 1 à 2000.")
    start,stop=float(real(t0,"temps initial")),float(real(end,"temps final"))
    if not -1e8<=start<stop<=1e8:raise ValueError("Intervalle temporel croissant dans [-1e8,1e8].")
    y=[float(real(v,"condition initiale")) for v in initial]
    if any(not math.isfinite(v) or abs(v)>1e12 for v in y):raise ValueError("Conditions initiales hors limites.")
    funcs=[s.lambdify([t]+vs,f,modules=["math"],dummify=True) for f in fs];n=int(n);step=(stop-start)/n
    def slope(time,state):
        try: d=[float(f(time,*state)) for f in funcs]
        except (ValueError,TypeError,OverflowError,ZeroDivisionError):raise ValueError("Champ non défini ou non réel.")
        if any(not math.isfinite(v) for v in d):raise ValueError("Champ non fini.")
        return d
    def add(a,b,factor):return [u+factor*v for u,v in zip(a,b)]
    points=[[[start,v]] for v in y]
    rows=[[str(0),f"{start:.10g}"]+[f"{v:.10g}" for v in y]]
    for i in range(n):
        time=start+i*step
        k1=slope(time,y)
        if method=="Euler":y=add(y,k1,step)
        else:
            k2=slope(time+step/2,add(y,k1,step/2));k3=slope(time+step/2,add(y,k2,step/2));k4=slope(time+step,add(y,k3,step))
            y=[v+step*(a+2*b+2*c+d)/6 for v,a,b,c,d in zip(y,k1,k2,k3,k4)]
        if any(not math.isfinite(v) or abs(v)>1e12 for v in y):raise ValueError("Intégration interrompue : divergence ou valeurs hors limites.")
        time=start+(i+1)*step
        for line,value in zip(points,y):line.append([time,value])
        if n<=50 or (i+1)%max(1,n//40)==0 or i+1==n:rows.append([str(i+1),f"{time:.10g}"]+[f"{v:.10g}" for v in y])
    out=result(s.Float(y[0],14) if len(y)==1 else s.Matrix([s.Float(v,14) for v in y]),[f"Méthode {method} à pas fixe : h = {step:.8g}.","Valeurs approchées au temps final. Tableau sous-échantillonné au-delà de 50 pas.","Aucun contrôle adaptatif de l'erreur ; comparer avec un pas plus petit. Les systèmes raides peuvent être instables."])
    out["table"]={"headers":["Pas",str(t)]+[str(v) for v in vs],"rows":rows}
    out["curves"]=[{"label":str(v),"points":line} for v,line in zip(vs,points)]
    return out

def euler_num(rhs,t,y,t0,y0,end,n):
    return ode_numeric([rhs],t,[y],t0,[y0],end,n,"Euler")

def rk4_num(rhs,t,y,t0,y0,end,n):
    return ode_numeric([rhs],t,[y],t0,[y0],end,n,"Runge-Kutta 4")

def systeme_rk4(expressions,t,variables,t0,initial,end,n):
    return ode_numeric(expressions,t,variables,t0,initial,end,n,"Runge-Kutta 4")

def laplace(expr,t,p):
    variables_multi([t,p],2,2);scalar_multi(expr,[t])
    value,abscissa,condition=s.laplace_transform(expr,t,p)
    return result(value,["Transformée unilatérale : ∫₀∞ f(t)e^(−pt)dt.",f"Abscisse de convergence fournie : {abscissa}.",f"Condition fournie : {condition}."])

def inverse_laplace(expr,p,t):
    variables_multi([p,t],2,2);scalar_multi(expr,[p])
    return result(s.inverse_laplace_transform(expr,p,t),["Transformée inverse de Laplace, convention causale de SymPy.","Heaviside et Dirac peuvent apparaître."])

def fourier(expr,x,k):
    variables_multi([x,k],2,2);scalar_multi(expr,[x])
    return result(s.fourier_transform(expr,x,k),["Convention SymPy : F(k) = ∫ f(x)e^(−2πikx)dx sur ℝ.","Une transformée non évaluée signifie que le moteur n'a pas trouvé de forme fermée."])

def inverse_fourier(expr,k,x):
    variables_multi([k,x],2,2);scalar_multi(expr,[k])
    return result(s.inverse_fourier_transform(expr,k,x),["Convention inverse : ∫ F(k)e^(2πikx)dk sur ℝ."])



# Géométrie euclidienne : coordonnées numériques réelles, calcul exact si possible.
def geo_vec(values,n=None):
    if not isinstance(values,list) or len(values) not in (2,3) or (n is not None and len(values)!=n):
        raise ValueError("Vecteur ou point de dimension 2 ou 3, dimensions compatibles.")
    return s.Matrix([real(v,"coordonnée") for v in values])

def geo_pair(a,b):
    u=geo_vec(a);return u,geo_vec(b,u.rows)

def geo_nonzero(v):
    if v.dot(v)==0:raise ValueError("Vecteur nul non autorisé.")
    return v

def geo_points(points):
    import math
    out=[[float(v) for v in p] for p in points]
    if any(not math.isfinite(v) or abs(v)>1e12 for p in out for v in p):raise ValueError("Coordonnées hors limites pour le graphique.")
    return out

def geo_plot(out,curves,markers=()):
    # Les résultats exacts sont disponibles même si le dessin est trop grand.
    try:
        out["curves"]=[{"label":name,"points":geo_points(pts)} for name,pts in curves]
        out["markers"]=geo_points(markers)
        out["equalAxes"]=True
    except (ValueError,OverflowError,TypeError):
        out.pop("curves",None);out.pop("markers",None)
        out["steps"].append("Dessin indisponible : coordonnées hors limites.")
    return out

def produit_scalaire(a,b):
    u,v=geo_pair(a,b)
    return result(s.simplify(u.dot(v)),["u·v = somme des produits des coordonnées correspondantes."])

def produit_vectoriel(a,b):
    u,v=geo_vec(a,3),geo_vec(b,3)
    return result(u.cross(v).applyfunc(s.simplify),["Produit vectoriel orienté en dimension 3."])

def produit_mixte(a,b,c0):
    u,v,w=geo_vec(a,3),geo_vec(b,3),geo_vec(c0,3)
    return result(s.simplify(u.dot(v.cross(w))),["u·(v×w) : volume orienté ; sa valeur absolue donne le volume du parallélépipède."])

def distance_points(a,b):
    u,v=geo_pair(a,b);d=v-u
    out=result(s.simplify(s.sqrt(d.dot(d))),["Distance euclidienne : norme de B−A."])
    if u.rows==2:geo_plot(out,[("Segment AB",[u,v])],[u,v])
    return out

def angle_vecteurs(a,b):
    u,v=geo_pair(a,b);geo_nonzero(u);geo_nonzero(v)
    cosine=s.simplify(u.dot(v)/s.sqrt(u.dot(u)*v.dot(v)))
    angle=s.acos(cosine)
    return result(angle,["θ = arccos((u·v)/(||u|| ||v||)), angle non orienté.",f"En degrés : {s.N(angle*180/s.pi,10)}."],"rad")

def projection(a,b):
    u,v=geo_pair(a,b);geo_nonzero(v)
    w=(u.dot(v)/v.dot(v)*v).applyfunc(s.simplify)
    out=result(w,["Projection orthogonale de u sur la direction v : (u·v)/(v·v) v.","Contrôle : (u−projection)·v = "+str(s.simplify((u-w).dot(v)))+"."])
    if u.rows==2:geo_plot(out,[("u",[[0,0],u]),("Projection",[[0,0],w]),("Composante orthogonale",[w,u])],[u,w])
    return out

def droite_intersection(a,u,b,v):
    p,d=geo_pair(a,u);q,e=geo_pair(b,v)
    if p.rows!=q.rows:raise ValueError("Dimensions incompatibles.")
    geo_nonzero(d);geo_nonzero(e)
    mat=d.row_join(-e);rhs=q-p
    rank=mat.rank();aug=mat.row_join(rhs).rank()
    if aug>rank:return result("Aucune intersection",["Droites parallèles distinctes ou gauches."])
    if rank<2:return result("Droites confondues",["Une infinité de points communs."])
    params=mat.gauss_jordan_solve(rhs)[0];point=(p+params[0]*d).applyfunc(s.simplify)
    out=result(point,["Résoudre A + λu = B + μv.",f"Paramètres λ = {params[0]}, μ = {params[1]}."])
    if p.rows==2:
        geo_plot(out,[("Droite 1 (portion)",[point-2*d,point+2*d]),("Droite 2 (portion)",[point-2*e,point+2*e])],[point])
    return out

def plan_droite(a,u,b,n):
    p,d,q,normal=[geo_vec(v,3) for v in (a,u,b,n)]
    geo_nonzero(d);geo_nonzero(normal)
    den=normal.dot(d);num=normal.dot(q-p)
    if den==0:return result("Droite contenue dans le plan" if num==0 else "Aucune intersection",["Tester n·u et n·(B−A)."])
    t=s.simplify(num/den)
    return result((p+t*d).applyfunc(s.simplify),["Plan défini par n·(X−B)=0.",f"Paramètre de la droite : {t}."])

def plans_intersection(a,n,b,m):
    p,u,q,v=[geo_vec(w,3) for w in (a,n,b,m)]
    geo_nonzero(u);geo_nonzero(v)
    direction=u.cross(v);rhs=s.Matrix([u.dot(p),v.dot(q)])
    mat=s.Matrix([list(u),list(v)])
    if direction.dot(direction)==0:
        return result("Plans confondus" if mat.rank()==mat.row_join(rhs).rank() else "Plans parallèles distincts",["Les normales sont colinéaires."])
    # Point de norme minimale sur la droite : orthogonal à sa direction.
    point=mat.col_join(direction.T).inv()*rhs.col_join(s.zeros(1,1))
    out=result(point,["Intersection : droite P + λd ; d = n₁×n₂.","P choisi orthogonal à d.","Contrôle des deux équations : "+str(mat*point-rhs)])
    out["table"]={"headers":["Élément","Coordonnées"],"rows":[["Point P",str(list(point))],["Direction d",str(list(direction))]]}
    return out

def distance_plan(a,b,n):
    p,q,u=[geo_vec(v,3) for v in (a,b,n)];geo_nonzero(u)
    return result(s.simplify(abs(u.dot(p-q))/s.sqrt(u.dot(u))),["Distance au plan : |n·(A−B)| / ||n||."])

def distance_droite(a,b,u):
    p,q=geo_pair(a,b);v=geo_nonzero(geo_vec(u,p.rows))
    w=q+(p-q).dot(v)/v.dot(v)*v
    out=result(s.simplify(s.sqrt((p-w).dot(p-w))),["Projeter A orthogonalement sur la droite B + λu, puis mesurer la distance."])
    if p.rows==2:geo_plot(out,[("Droite (portion)",[w-2*v,w+2*v]),("Distance",[p,w])],[p,w])
    return out

def cercle(center,r):
    a=geo_vec(center,2);positive(r,"rayon");real(r,"rayon")
    x,y=s.symbols("x y");eq=s.Eq((x-a[0])**2+(y-a[1])**2,r*r)
    out=result(eq,["Équation cartésienne du cercle.",f"Aire : {s.pi*r*r}.",f"Périmètre : {2*s.pi*r}."])
    import math
    try:
        cx,cy=map(float,a);rr=float(r)
        geo_plot(out,[("Cercle",[[cx+rr*math.cos(2*math.pi*i/240),cy+rr*math.sin(2*math.pi*i/240)] for i in range(241)])],[a])
    except (ValueError,OverflowError):pass
    return out

def sphere(center,r):
    a=geo_vec(center,3);positive(r,"rayon");real(r,"rayon")
    x,y,z=s.symbols("x y z")
    return result(s.Eq(sum((v-u)**2 for v,u in zip((x,y,z),a)),r*r),["Équation cartésienne de la sphère.",f"Aire : {4*s.pi*r*r}.",f"Volume de la boule : {4*s.pi*r**3/3}."])

def conique(kind,center,a,b):
    p=geo_vec(center,2);positive(a,"demi-axe ou paramètre");real(a,"a");real(b,"b")
    x,y=s.symbols("x y");X,Y=x-p[0],y-p[1]
    if kind=="ellipse":
        positive(b,"demi-axe b");eq=s.Eq(X**2/a**2+Y**2/b**2,1)
    elif kind=="hyperbole":
        positive(b,"demi-axe b");eq=s.Eq(X**2/a**2-Y**2/b**2,1)
    elif kind=="parabole":
        if b!=0:raise ValueError("Parabole : utiliser b=0 ; y−cy=(x−cx)²/(4a).")
        eq=s.Eq(Y,X**2/(4*a))
    else:raise ValueError("Type : ellipse, hyperbole ou parabole.")
    out=result(eq,["Conique à axes parallèles aux axes cartésiens ; parabole ouverte vers +y."])
    import math
    try:
        cx,cy=map(float,p);aa,bb=float(a),float(b)
        if kind=="ellipse":curves=[("Ellipse",[[cx+aa*math.cos(2*math.pi*i/240),cy+bb*math.sin(2*math.pi*i/240)] for i in range(241)])]
        elif kind=="hyperbole":curves=[("Branche "+str(sign),[[cx+sign*aa*math.cosh(t),cy+bb*math.sinh(t)] for i in range(241) for t in [-2+i/60]]) for sign in (-1,1)]
        else:curves=[("Parabole",[[cx+t,cy+t*t/(4*aa)] for i in range(241) for t in [aa*(-4+i/30)]])]
        geo_plot(out,curves)
    except (ValueError,OverflowError):pass
    return out

def rotation2d(point,angle,center=None):
    p=geo_vec(point,2);o=geo_vec(center,2) if center is not None else s.zeros(2,1);real(angle,"angle")
    m=s.Matrix([[s.cos(angle),-s.sin(angle)],[s.sin(angle),s.cos(angle)]])
    q=(o+m*(p-o)).applyfunc(s.simplify)
    return geo_plot(result(q,["Rotation plane directe (sens trigonométrique), angle en radians."]),[("Avant",[o,p]),("Après",[o,q])],[o,p,q])

def translation(point,v):
    p,u=geo_pair(point,v);q=(p+u).applyfunc(s.simplify)
    out=result(q,["Translation : P′ = P + v."])
    if p.rows==2:geo_plot(out,[("Translation",[p,q])],[p,q])
    return out

def coordonnees(point,source,target):
    # Convention sphérique : r, azimut θ, colatitude φ depuis +z.
    sizes={"cartesien":None,"polaire":2,"cylindrique":3,"spherique":3}
    if source not in sizes or target not in sizes:raise ValueError("Systèmes : cartesien, polaire, cylindrique, spherique.")
    p=geo_vec(point,sizes[source]);dim=p.rows
    if sizes[target] not in (None,dim):raise ValueError("Conversion sans changement de dimension.")
    if source=="cartesien":v=p
    elif source=="polaire":
        r,t=p;nonnegative(r,"rayon");v=s.Matrix([r*s.cos(t),r*s.sin(t)])
    elif source=="cylindrique":
        r,t,z=p;nonnegative(r,"rayon");v=s.Matrix([r*s.cos(t),r*s.sin(t),z])
    else:
        r,t,phi=p;nonnegative(r,"rayon")
        if not 0<=phi<=s.pi:raise ValueError("Colatitude entre 0 et π.")
        v=s.Matrix([r*s.sin(phi)*s.cos(t),r*s.sin(phi)*s.sin(t),r*s.cos(phi)])
    v=v.applyfunc(s.simplify);x,y=v[:2];rho=s.simplify(s.sqrt(x*x+y*y));theta=s.atan2(y,x) if rho!=0 else s.S.Zero
    if target=="cartesien":q=v
    elif target=="polaire":q=s.Matrix([rho,theta])
    elif target=="cylindrique":q=s.Matrix([rho,theta,v[2]])
    else:
        r=s.simplify(s.sqrt(v.dot(v)));phi=s.acos(v[2]/r) if r!=0 else s.S.Zero;q=s.Matrix([r,theta,phi])
    return result(q.applyfunc(s.simplify),["Angles en radians. Azimut atan2(y,x), choisi égal à 0 sur l'axe vertical ou à l'origine.","Convention sphérique (r, azimut, colatitude mesurée depuis +z). À l'origine, la colatitude est fixée à 0 par convention."])



# Physique avancée. Toutes les grandeurs sont en SI, sauf indication.
def phys_real(v,name,strict=False):
    real(v,name)
    if strict and v<=0:raise ValueError(name+" doit être strictement positif.")
    return v

def phys_complex(v):
    if not isinstance(v,s.Expr) or v.free_symbols or v.is_finite is not True:raise ValueError("Nombre réel ou complexe fini attendu.")
    return v

def impedance_rlc(r,l,cap,f):
    nonnegative(r,"résistance");nonnegative(l,"inductance");nonnegative(cap,"capacité");phys_real(f,"fréquence",True)
    w=2*s.pi*f
    z=r+s.I*w*l
    # cap=0 représente l'absence de condensateur en série.
    if cap!=0:z+=1/(s.I*w*cap)
    if z==0:raise ValueError("Impédance nulle : court-circuit idéal.")
    return result(s.simplify(z),["Impédance série Z = R + jωL + 1/(jωC). C=0 signifie condensateur absent.",f"Module : {s.simplify(s.Abs(z))} Ω.",f"Argument : {s.arg(z)} rad."],"Ω")

def circuit_noeuds(n,branches,voltages,currents):
    # Analyse nodale modifiée. Branche [a,b,Z], source U [a,b,E],
    # source I [a,b,J] : orientation positive de a vers b.
    if n.is_Integer is not True or not 2<=n<=8:raise ValueError("De 2 à 8 nœuds, masse = 0.")
    n=int(n)
    if any(not isinstance(group,list) for group in (branches,voltages,currents)) or len(branches)+len(voltages)+len(currents)>20 or len(voltages)>5:raise ValueError("Au plus 20 branches et 5 sources de tension.")
    def read(group,kind):
        rows=[]
        for row in group:
            if not isinstance(row,list) or len(row)!=3:raise ValueError("Chaque branche est [a,b,valeur].")
            a,b,z=row
            if a.is_Integer is not True or b.is_Integer is not True or not 0<=a<n or not 0<=b<n or a==b:raise ValueError("Nœuds entiers distincts compris entre 0 et n−1.")
            z=phys_complex(z)
            if kind=="Z" and z==0:raise ValueError("Impédance nulle : utiliser une source de tension de 0 V pour un court-circuit.")
            rows.append((int(a),int(b),z))
        return rows
    zs=read(branches,"Z");es=read(voltages,"E");js=read(currents,"J")
    m=n-1;size=m+len(es);A=s.zeros(size);B=s.zeros(size,1)
    def incidence(a,b):
        d=s.zeros(m,1)
        if a:d[a-1]=1
        if b:d[b-1]=-1
        return d
    for a,b,z in zs:
        d=incidence(a,b);A[:m,:m]+=d*d.T/z
    for k,(a,b,e) in enumerate(es):
        d=incidence(a,b);A[:m,m+k]=d;A[m+k,:m]=d.T;B[m+k,0]=e
    for a,b,j in js:B[:m,0]-=incidence(a,b)*j
    if A.rank()!=size:
        if A.row_join(B).rank()>A.rank():raise ValueError("Circuit incompatible : sources ou contraintes contradictoires.")
        raise ValueError("Circuit indéterminé : vérifier la masse, les nœuds flottants et les sources idéales.")
    solution=(A.inv()*B).applyfunc(s.simplify)
    v=[s.S.Zero]+list(solution[:m]);rows=[];power=s.S.Zero
    for kind,group in (("Z",zs),("U",es),("I",js)):
        for k,(a,b,z) in enumerate(group):
            dv=s.simplify(v[a]-v[b])
            i=s.simplify(dv/z) if kind=="Z" else solution[m+k] if kind=="U" else z
            p=s.simplify(dv*s.conjugate(i));power+=p
            rows.append([kind+str(k+1),f"{a} → {b}",str(dv),str(i),str(p)])
    out=result(s.Matrix(v),["Analyse nodale modifiée : loi des nœuds et contraintes des sources de tension.","Résidu du système : "+str((A*solution-B).applyfunc(s.simplify))+".","Somme des puissances complexes absorbées : "+str(s.simplify(power))+".","En alternatif, saisir des phaseurs efficaces et des impédances à une fréquence commune ; S = U·conj(I). En continu, les valeurs sont réelles."])
    out["table"]={"headers":["Branche","Sens","U (V)","I (A)","S (VA)"],"rows":rows}
    out["checks"]=[f"V({i}) = {value} V" for i,value in enumerate(v)]
    return out

def puissance_ac(z,u):
    z,u=phys_complex(z),phys_complex(u)
    if z==0:raise ValueError("Impédance non nulle.")
    i=s.simplify(u/z);p=s.simplify(u*s.conjugate(i));a=s.Abs(p)
    out=result(p,["Phaseurs efficaces : I=U/Z, S=U·conj(I).","Convention récepteur : P>0 signifie puissance absorbée."])
    out["table"]={"headers":["Grandeur","Valeur","Unité"],"rows":[["Courant",str(i),"A"],["Active",str(s.re(p)),"W"],["Réactive",str(s.im(p)),"var"],["Apparente",str(a),"VA"],["Facteur de puissance",str(s.simplify(s.re(p)/a)) if a!=0 else "Non défini",""]]}
    return out

def coulomb(q1,q2,r):
    real(q1,"charge 1");real(q2,"charge 2");phys_real(r,"distance",True)
    return result(s.Rational("8.9875517923e9")*q1*q2/r**2,["Force radiale signée entre deux charges ponctuelles dans le vide : k q₁q₂/r².","Positive : répulsion ; négative : attraction."],"N")

def champ_electrique(q,r):
    real(q,"charge");phys_real(r,"distance",True)
    return result(s.Rational("8.9875517923e9")*q/r**2,["Composante radiale du champ d'une charge ponctuelle dans le vide."],"V/m")

def force_lorentz(q,v,E,B):
    real(q,"charge");vv,ee,bb=[geo_vec(x,3) for x in (v,E,B)]
    return result((q*(ee+vv.cross(bb))).applyfunc(s.simplify),["Force de Lorentz : q(E+v×B), dans un même référentiel inertiel."],"N")

def induction(n,flux_initial,flux_final,dt):
    if n.is_Integer is not True or n<1:raise ValueError("Nombre de spires entier positif.")
    real(flux_initial,"flux initial");real(flux_final,"flux final");phys_real(dt,"durée",True)
    return result(-n*(flux_final-flux_initial)/dt,["F.é.m. moyenne : −N ΔΦ/Δt, convention de Faraday-Lenz."],"V")

def hydrostatique(rho,g,h0,p0=s.S.Zero):
    phys_real(rho,"masse volumique",True);phys_real(g,"gravité",True);nonnegative(h0,"profondeur");nonnegative(p0,"pression de référence")
    return result(p0+rho*g*h0,["Fluide incompressible au repos : p=p₀+ρgh ; profondeur mesurée vers le bas."],"Pa")

def archimede(rho,volume,g=s.Rational("9.80665")):
    phys_real(rho,"masse volumique",True);nonnegative(volume,"volume déplacé");phys_real(g,"gravité",True)
    return result(rho*volume*g,["Norme de la poussée d'Archimède, dirigée vers le haut : ρVg."],"N")

def bernoulli(p1,rho,v1,z1,v2,z2,g=s.Rational("9.80665")):
    nonnegative(p1,"pression absolue");phys_real(rho,"masse volumique",True);nonnegative(v1,"vitesse");nonnegative(v2,"vitesse")
    real(z1,"altitude");real(z2,"altitude");phys_real(g,"gravité",True)
    value=s.simplify(p1+rho*(v1*v1-v2*v2)/2+rho*g*(z1-z2))
    if value<0:raise ValueError("Pression absolue négative : hypothèses incompatibles.")
    return result(value,["p+½ρv²+ρgz constant le long d'une ligne de courant idéale stationnaire, sans pertes ni machine."],"Pa")

def reynolds(rho,v,length,mu):
    phys_real(rho,"masse volumique",True);nonnegative(v,"vitesse");phys_real(length,"longueur caractéristique",True);phys_real(mu,"viscosité dynamique",True)
    return result(rho*v*length/mu,["Re=ρvL/μ, nombre sans dimension. Le régime dépend de la géométrie."])

def poiseuille(dp,r,length,mu):
    real(dp,"différence de pression");phys_real(r,"rayon",True);phys_real(length,"longueur",True);phys_real(mu,"viscosité",True)
    return result(s.pi*r**4*dp/(8*mu*length),["Débit volumique signé, tube cylindrique, écoulement laminaire établi et fluide newtonien incompressible."],"m³/s")

def carnot(th,tc):
    phys_real(th,"température chaude",True);phys_real(tc,"température froide",True)
    if tc>=th:raise ValueError("Température froide strictement inférieure à la température chaude.")
    return result(1-tc/th,["Rendement maximal d'un moteur réversible de Carnot, températures absolues en kelvins."])

def travail_isotherme(n,t,v1,v2):
    phys_real(n,"quantité de matière",True);phys_real(t,"température",True);phys_real(v1,"volume initial",True);phys_real(v2,"volume final",True)
    return result(n*s.Rational("8.31446261815324")*t*s.log(v2/v1),["Gaz parfait, transformation isotherme réversible.","Travail fourni par le gaz : W=nRT ln(V₂/V₁). Positif en expansion."],"J")

def vis_viva(m,r,a):
    phys_real(m,"masse centrale",True);phys_real(r,"distance",True);phys_real(a,"demi-grand axe",True)
    if r>=2*a:raise ValueError("Orbite elliptique non dégénérée : r < 2a.")
    return result(s.sqrt(s.Rational("6.67430e-11")*m*(2/r-1/a)),["Équation vis-viva, approximation à deux corps avec masse orbitante négligeable."],"m/s")

def energie_relativiste(m,v):
    phys_real(m,"masse au repos",True);nonnegative(v,"vitesse")
    c0=s.Integer(299792458)
    if v>=c0:raise ValueError("Vitesse strictement inférieure à c.")
    gamma=1/s.sqrt(1-(v/c0)**2)
    return result(s.simplify((gamma-1)*m*c0**2),["Énergie cinétique relativiste : (γ−1)mc².",f"Énergie totale : {gamma*m*c0**2} J."],"J")

def puits_quantique(n,m,length):
    if n.is_Integer is not True or n<1:raise ValueError("Nombre quantique entier positif.")
    phys_real(m,"masse",True);phys_real(length,"largeur",True)
    value=n*n*s.Rational("6.62607015e-34")**2/(8*m*length**2)
    return result(value,["Particule non relativiste dans un puits de potentiel infini 1D de largeur L.",f"Énergie en eV : {s.N(value/s.Rational('1.602176634e-19'),10)}."],"J")

def propagation(expr,variables,values,uncertainties):
    vs=variables_multi(variables,1,6);scalar_multi(expr,vs)
    if not isinstance(values,list) or not isinstance(uncertainties,list) or len(values)!=len(vs) or len(uncertainties)!=len(vs):raise ValueError("Une valeur et une incertitude-type par variable.")
    for v in values:real(v,"valeur")
    for u in uncertainties:nonnegative(u,"incertitude-type")
    subs=dict(zip(vs,values));nominal=s.simplify(expr.subs(subs));real(nominal,"résultat nominal")
    derivatives=[s.simplify(s.diff(expr,v).subs(subs)) for v in vs]
    for v in derivatives:real(v,"coefficient de sensibilité")
    contributions=[s.simplify((d*u)**2) for d,u in zip(derivatives,uncertainties)]
    combined=s.simplify(s.sqrt(sum(contributions)))
    out=result(combined,["Propagation linéarisée (premier ordre), variables indépendantes : u²(f)=Σ(∂f/∂xᵢ)²u²(xᵢ).",f"Valeur nominale : {nominal}.","Les corrélations et les effets non linéaires ne sont pas inclus."])
    out["table"]={"headers":["Variable","Valeur","u(x)","Sensibilité","Contribution u²"],"rows":[[str(v),str(x),str(u),str(d),str(c)] for v,x,u,d,c in zip(vs,values,uncertainties,derivatives,contributions)]}
    return out



# Chimie organique : sous-ensemble SMILES neutre, non aromatique, sans stéréochimie.
ORGANIC_VALENCE={"C":4,"N":3,"O":2,"F":1,"Cl":1,"Br":1,"I":1}
def parse_organic(smiles):
    if not isinstance(smiles,str) or not 1<=len(smiles)<=180:raise ValueError("SMILES de 1 à 180 caractères.")
    tokens=re.findall(r"Cl|Br|[CNOFI]|[()=#$1-9-]",smiles)
    if "".join(tokens)!=smiles or "$" in tokens:raise ValueError("Sous-ensemble SMILES : C, N, O, F, Cl, Br, I ; liaisons -, =, # ; branches et cycles 1–9. Aromaticité, charges, isotopes et stéréochimie non pris en charge.")
    atoms0=[];bonds=[];branches=[];rings={};current=None;pending=None;last=None
    def connect(a,b,order):
        if a==b or any({i,j}=={a,b} for i,j,k in bonds):raise ValueError("Liaison cyclique invalide ou dupliquée.")
        bonds.append((a,b,order))
    for token in tokens:
        if token in ORGANIC_VALENCE:
            if len(atoms0)>=40:raise ValueError("40 atomes lourds maximum.")
            index=len(atoms0);atoms0.append(token)
            if current is not None:connect(current,index,pending or 1)
            current=index;pending=None
        elif token in ("-","=","#"):
            if current is None or pending is not None:raise ValueError("Liaison mal placée.")
            pending={"-":1,"=":2,"#":3}[token]
        elif token=="(":
            if current is None or pending is not None or last in ("(","-","=","#"):raise ValueError("Branche mal placée.")
            branches.append((current,len(atoms0)))
        elif token==")":
            if not branches or pending is not None or last=="(":raise ValueError("Branche invalide.")
            current,start=branches.pop()
            if len(atoms0)==start:raise ValueError("Branche vide.")
        else:
            if current is None or last=="(":raise ValueError("Fermeture de cycle mal placée.")
            if token not in rings:rings[token]=(current,pending)
            else:
                other,order=rings.pop(token)
                if pending is not None and order is not None and pending!=order:raise ValueError("Ordres de liaison cyclique contradictoires.")
                connect(other,current,pending or order or 1)
            pending=None
        last=token
    if not atoms0 or branches or rings or pending is not None:raise ValueError("Structure incomplète : branche, cycle ou liaison non fermé.")
    adj=[[] for _ in atoms0]
    for a,b,o in bonds:adj[a].append((b,o));adj[b].append((a,o))
    hydrogens=[ORGANIC_VALENCE[e]-sum(o for _,o in adj[i]) for i,e in enumerate(atoms0)]
    if min(hydrogens)<0:raise ValueError("Valence incompatible avec un atome neutre du sous-ensemble.")
    counts={}
    for e in atoms0:counts[e]=counts.get(e,0)+1
    if sum(hydrogens):counts["H"]=sum(hydrogens)
    return atoms0,bonds,adj,hydrogens,counts

def hill_formula(counts):
    order=(["C"]+(["H"] if "H" in counts else [])+sorted(e for e in counts if e not in ("C","H"))) if "C" in counts else sorted(counts)
    return "".join(e+(str(counts[e]) if counts[e]!=1 else "") for e in order if counts[e])

def organic_groups(elements,adj,hydrogens,bonds):
    groups={}
    def add(name,i):groups.setdefault(name,set()).add(i)
    for i,e in enumerate(elements):
        neighbors=adj[i]
        if e=="C":
            carbonyl=any(elements[j]=="O" and o==2 for j,o in neighbors)
            if carbonyl:
                single_o=[j for j,o in neighbors if elements[j]=="O" and o==1]
                single_n=[j for j,o in neighbors if elements[j]=="N" and o==1]
                if any(hydrogens[j]>0 for j in single_o):add("Acide carboxylique",i)
                elif any(hydrogens[j]==0 and any(elements[k]=="C" and k!=i for k,_ in adj[j]) for j in single_o):add("Ester (motif C(=O)–O–C)",i)
                elif single_n:add("Amide (motif C(=O)–N)",i)
                elif hydrogens[i]>0 and not single_o:add("Aldéhyde",i)
                elif sum(elements[j]=="C" and o==1 for j,o in neighbors)==2:add("Cétone",i)
                else:add("Carbonyle non classé",i)
            if any(elements[j]=="N" and o==3 for j,o in neighbors):add("Nitrile",i)
            if any(elements[j] in ("F","Cl","Br","I") for j,_ in neighbors):add("Motif carbone–halogène",i)
        if e=="O":
            cs=[j for j,o in neighbors if elements[j]=="C" and o==1]
            nonacyl=[j for j in cs if not any(elements[k]=="O" and o==2 for k,o in adj[j])]
            if hydrogens[i]==1 and len(nonacyl)==1:
                if all(o==1 for _,o in adj[nonacyl[0]]):add("Alcool",i)
                else:add("Hydroxyle sur carbone insaturé",i)
            if len(nonacyl)==2:add("Éther",i)
        if e=="N" and any(elements[j]=="C" for j,_ in neighbors) and all(o==1 for _,o in neighbors) and not any(elements[j]=="C" and any(elements[k]=="O" and order==2 for k,order in adj[j]) for j,_ in neighbors):
            add("Amine (motif)",i)
    for a,b,o in bonds:
        if elements[a]==elements[b]=="C" and o in (2,3):add("Liaison C=C" if o==2 else "Liaison C≡C",(a,b))
    return groups

MOLECULES={
    "methane":"C","éthane":"CC","ethane":"CC","propane":"CCC","butane":"CCCC",
    "éthène":"C=C","ethene":"C=C","éthyne":"C#C","ethyne":"C#C",
    "méthanol":"CO","methanol":"CO","éthanol":"CCO","ethanol":"CCO",
    "propan-2-ol":"CC(O)C","propan-1-ol":"CCCO","acétone":"CC(=O)C","acetone":"CC(=O)C",
    "propanone":"CC(=O)C","acide éthanoïque":"CC(=O)O","acide ethanoique":"CC(=O)O",
    "acide acétique":"CC(=O)O","éthanoate d'éthyle":"CC(=O)OCC",
    "éthanal":"CC=O","ethanal":"CC=O","cyclohexane":"C1CCCCC1",
    "éthylamine":"CCN","ethylamine":"CCN","éther diméthylique":"COC","eau":"O","ammoniac":"N"
}

def molecule(smiles):
    elements,bonds,adj,hydrogens,counts=parse_organic(smiles)
    formula=hill_formula(counts)
    mass=sum(s.Rational(MASSES[e])*n for e,n in counts.items())
    groups=organic_groups(elements,adj,hydrogens,bonds)
    cycles=len(bonds)-len(elements)+1
    dbe=cycles+sum(o-1 for _,_,o in bonds)
    names=[name for name,code in MOLECULES.items() if code==smiles]
    out=result(formula,["Hydrogènes implicites déduits des valences neutres usuelles.","Indice d'insaturation : nombre de cycles indépendants + doubles liaisons + deux fois les triples.", "Les groupes fonctionnels sont des motifs structuraux ; aucune nomenclature IUPAC ou stéréochimie générale."])
    out["table"]={"headers":["Propriété","Valeur"],"rows":[["SMILES fourni",smiles],["Masse molaire (g/mol)",str(s.N(mass,10))],["Atomes lourds",str(len(elements))],["Hydrogènes",str(sum(hydrogens))],["Cycles indépendants",str(cycles)],["Indice d'insaturation",str(dbe)],["Motifs reconnus",", ".join(f"{name} × {len(ids)}" for name,ids in groups.items()) or "Aucun motif du catalogue"],["Nom du catalogue (chaîne identique)",", ".join(names) or "Non renseigné"]]}
    out["molecule"]={"atoms":[{"element":e,"hydrogens":h} for e,h in zip(elements,hydrogens)],"bonds":[list(b) for b in bonds]}
    return out

def molecule_nom(name):
    if not isinstance(name,str) or name.strip().lower() not in MOLECULES:raise ValueError("Nom absent du catalogue local : utiliser molecule avec un SMILES compatible.")
    return molecule(MOLECULES[name.strip().lower()])

def insaturation(formula):
    counts,charge=species(formula)
    if charge or not counts or "C" not in counts or set(counts)-{"C","H","N","O","F","Cl","Br","I"}:raise ValueError("Formule organique neutre CHNO/halogènes, avec carbone.")
    value=1+counts.get("C",0)+(s.Integer(counts.get("N",0))-counts.get("H",0)-sum(counts.get(e,0) for e in ("F","Cl","Br","I")))/2
    if value<0 or value.is_Integer is not True:raise ValueError("Indice incompatible avec une molécule neutre fermée selon les valences usuelles.")
    return result(value,["I=1+C+(N−H−X)/2 ; X = nombre d'halogènes.","Ne détermine ni la structure ni la stéréochimie."])

def isomeres_formule(a,b):
    ca=parse_organic(a)[4];cb=parse_organic(b)[4]
    # Même formule nécessaire mais pas suffisante : deux SMILES peuvent désigner le même graphe.
    if ca!=cb:return result("Formules différentes",["Les molécules ne sont pas isomères de constitution de même formule."])
    return result("Même formule : "+hill_formula(ca),["Condition nécessaire à l'isomérie, pas une preuve de structures distinctes.","Les chaînes SMILES peuvent représenter la même molécule ; pas de canonisation ni de stéréochimie."])

def solubilite(ksp,coefficients):
    phys_real(ksp,"Ksp",True)
    if not isinstance(coefficients,list) or not 1<=len(coefficients)<=4 or any(v.is_Integer is not True or not 1<=v<=6 for v in coefficients):raise ValueError("Coefficients stœchiométriques entiers positifs (1 à 6).")
    total=sum(coefficients);factor=s.prod(v**v for v in coefficients)
    value=(ksp/factor)**(1/total)
    return result(s.N(value,12),["Dissolution idéale dans l'eau pure : Ksp=∏(νᵢs)^νᵢ.","Néglige complexation, protonation et coefficients d'activité."],"mol/L")

def solubilite_ion_commun(ksp,coefficients,initial):
    import math
    phys_real(ksp,"Ksp",True)
    if not isinstance(coefficients,list) or not 1<=len(coefficients)<=4 or any(v.is_Integer is not True or not 1<=v<=6 for v in coefficients) or not isinstance(initial,list) or len(initial)!=len(coefficients):raise ValueError("Coefficients 1 à 6 et une concentration initiale par ion.")
    for v in initial:nonnegative(v,"concentration")
    k=float(s.log(ksp));nus=list(map(int,coefficients));cs=list(map(float,initial))
    if not math.isfinite(k) or any(not math.isfinite(v) for v in cs):raise ValueError("Données hors limites numériques.")
    def logq(x):return sum(n*math.log(v+n*x) if v+n*x>0 else -math.inf for n,v in zip(nus,cs))
    if logq(0)>=k:return result(s.S.Zero,["Solution initiale saturée ou sursaturée ; dissolution supplémentaire non favorable. La précipitation éventuelle n'est pas calculée."],"mol/L")
    hi=1.
    while logq(hi)<k:
        hi*=2
        if hi>1e8:raise ValueError("Solubilité hors limites.")
    lo=0.
    for _ in range(1100):
        mid=(lo+hi)/2
        if mid in (lo,hi) or hi-lo<=1e-12*hi:break
        if logq(mid)<k:lo=mid
        else:hi=mid
    value=(lo+hi)/2
    if value==0:raise ValueError("Solubilité sous la précision numérique.")
    return result(s.Float(value,12),["Résoudre ∏(cᵢ,0+νᵢs)^νᵢ=Ksp par dichotomie logarithmique.","Solution idéale, volume constant, équilibre de dissolution seul."],"mol/L")

def gibbs(dh,ds,temp):
    real(dh,"enthalpie");real(ds,"entropie");phys_real(temp,"température",True)
    return result(dh-temp*ds,["ΔG=ΔH−TΔS ; ΔH en J/mol, ΔS en J/(mol·K).","Le signe de ΔG renseigne sur la direction thermodynamique aux conditions considérées, pas sur la vitesse."],"J/mol")

def constante_equilibre(dg,temp):
    real(dg,"énergie libre standard");phys_real(temp,"température",True)
    value=s.exp(-dg/(s.Rational("8.31446261815324")*temp))
    return result(value,["ΔG°=−RT ln K ; K thermodynamique sans dimension, activités relatives aux états standard."])

def van_t_hoff(k1,dh,t1,t2):
    phys_real(k1,"K initial",True);real(dh,"enthalpie standard");phys_real(t1,"T initiale",True);phys_real(t2,"T finale",True)
    return result(k1*s.exp(-dh/s.Rational("8.31446261815324")*(1/t2-1/t1)),["ln(K₂/K₁)=−ΔH°/R(1/T₂−1/T₁), enthalpie standard supposée constante ; unités J/mol et K."])

def arrhenius(prefactor,ea,temp):
    phys_real(prefactor,"facteur préexponentiel",True);nonnegative(ea,"énergie d'activation");phys_real(temp,"température",True)
    return result(prefactor*s.exp(-ea/(s.Rational("8.31446261815324")*temp)),["k=A exp(−Ea/RT), Ea en J/mol, T en K ; k dans l'unité de A."])

def cinetique_ordre(c0,k,t,order):
    nonnegative(c0,"concentration initiale");nonnegative(k,"constante");nonnegative(t,"durée")
    if order not in (0,1,2):raise ValueError("Ordre 0, 1 ou 2.")
    if order==0:value=max(s.S.Zero,c0-k*t)
    elif order==1:value=c0*s.exp(-k*t)
    else:value=c0/(1+k*c0*t)
    out=result(value,["Loi intégrée −dC/dt=k C^n pour un seul réactif, k constant.","Ordre 0 : arrêt à épuisement ; ordre 1 : exponentielle ; ordre 2 : C₀/(1+kC₀t).","Temps et unités de k cohérents avec C exprimée en mol/L."])
    out["unit"]="mol/L"
    if 0<t<=1e8 and c0<=1e8 and k<=1e8:
        import math
        a,b,end=map(float,(c0,k,t))
        def at(x):return max(0.,a-b*x) if order==0 else a*math.exp(-b*x) if order==1 else a/(1+b*a*x)
        out["curves"]=[{"label":"Concentration","points":[[x,at(x)] for i in range(301) for x in [end*i/300]]}]
    return out



# Bio-informatique et géophysique : modèles pédagogiques, séquences courtes.
def nucleotides(seq):
    seq=sequence_clean(seq,"ACGTU")
    if "T" in seq and "U" in seq:raise ValueError("Ne pas mélanger thymine et uracile.")
    return seq

def alignement(a,b,mode="global"):
    a,b=nucleotides(a),nucleotides(b)
    if ("T" in a and "U" in b) or ("U" in a and "T" in b):raise ValueError("Comparer deux séquences du même alphabet.")
    if mode not in ("global","local"):raise ValueError("Mode global ou local.")
    n,m=len(a),len(b);gap=-2
    dp=[[0]*(m+1) for _ in range(n+1)];trace=[[0]*(m+1) for _ in range(n+1)]
    if mode=="global":
        for i in range(1,n+1):dp[i][0]=i*gap;trace[i][0]=2
        for j in range(1,m+1):dp[0][j]=j*gap;trace[0][j]=3
    best=(0,0,0)
    for i in range(1,n+1):
        for j in range(1,m+1):
            scores=[dp[i-1][j-1]+(2 if a[i-1]==b[j-1] else -1),dp[i-1][j]+gap,dp[i][j-1]+gap]
            value=max(scores)
            if mode=="local" and value<=0:continue
            dp[i][j]=value;trace[i][j]=scores.index(value)+1
            if value>best[0]:best=(value,i,j)
    score,i,j=best if mode=="local" else (dp[n][m],n,m)
    end_a,end_b=i,j;aa=[];bb=[]
    while i or j:
        d=trace[i][j]
        if d==0:break
        if d==1:aa.append(a[i-1]);bb.append(b[j-1]);i-=1;j-=1
        elif d==2:aa.append(a[i-1]);bb.append("-");i-=1
        else:aa.append("-");bb.append(b[j-1]);j-=1
    aa="".join(reversed(aa));bb="".join(reversed(bb));middle="".join("|" if x==y else " " if "-" in (x,y) else "." for x,y in zip(aa,bb))
    matches=middle.count("|");length=len(aa)
    out=result(score,["Needleman-Wunsch (global) ou Smith-Waterman (local). Score : +2 identité, −1 substitution, −2 par caractère de gap.","Un alignement optimal est retourné ; les égalités sont départagées dans l'ordre diagonale, haut, gauche.","Identité calculée sur toutes les colonnes alignées, gaps inclus ; pas de significativité statistique."])
    out["alignment"]=[aa,middle,bb]
    out["table"]={"headers":["Indicateur","Valeur"],"rows":[["Colonnes",str(length)],["Identités",str(matches)],["Identité (%)",f"{100*matches/length:.2f}" if length else "Non définie"],["Intervalle A (1-indexé)",f"{i+1}–{end_a}" if length else "Vide"],["Intervalle B (1-indexé)",f"{j+1}–{end_b}" if length else "Vide"]]}
    return out

def orf(sequence,minimum=s.Integer(1)):
    seq=nucleotides(sequence).replace("U","T")
    if minimum.is_Integer is not True or not 1<=minimum<=130:raise ValueError("Longueur minimale en acides aminés : entier 1 à 130.")
    rev=seq.translate(str.maketrans("ACGT","TGCA"))[::-1]
    rows=[]
    for strand,data in (("+",seq),("-",rev)):
        for frame in range(3):
            starts=[]
            for pos in range(frame,len(data)-2,3):
                codon=data[pos:pos+3]
                if codon=="ATG":starts.append(pos)
                if codon in ("TAA","TAG","TGA"):
                    for start in starts:
                        count=(pos-start)//3
                        if count<minimum:continue
                        protein="".join(CODONS[data[k:k+3].replace("T","U")] for k in range(start,pos,3))
                        a,b=(start+1,pos+3) if strand=="+" else (len(seq)-pos-2,len(seq)-start)
                        rows.append([strand+str(frame+1),str(a),str(b),str(count),protein])
                    starts=[]
    rows.sort(key=lambda r:(-int(r[3]),int(r[1]),r[0]))
    out=result(len(rows),["Recherche des ORF complets sur six cadres, départ ATG et stop TAA/TAG/TGA (code standard).","Coordonnées 1-indexées inclusives sur la séquence fournie ; le stop est inclus dans les coordonnées, exclu de la protéine.","Un ORF n'est pas une preuve d'expression ou de fonction biologique."])
    out["table"]={"headers":["Cadre","Début","Fin","Acides aminés","Traduction"],"rows":rows}
    return out

AA_MASSES=dict(zip("ARNDCQEGHILKMFPSTWYV",map(s.Rational,["89.093","174.201","132.118","133.103","121.158","146.145","147.130","75.067","155.155","131.173","131.173","146.188","149.211","165.190","115.131","105.093","119.119","204.226","181.189","117.146"])))
def proteine(sequence):
    seq=sequence_clean(sequence,"ARNDCQEGHILKMFPSTWYV")
    mass=sum(AA_MASSES[a] for a in seq)-(len(seq)-1)*s.Rational("18.015")
    rows=[[a,str(seq.count(a)),f"{100*seq.count(a)/len(seq):.2f}"] for a in AA_MASSES if a in seq]
    out=result(s.N(mass,10),["Masse molaire moyenne approximative d'une chaîne peptidique linéaire non modifiée : somme des acides aminés libres moins une H₂O par liaison peptidique.","Ne tient pas compte des modifications post-traductionnelles, ponts disulfure, structures ou charges."],"g/mol")
    out["table"]={"headers":["Acide aminé","Effectif","Pourcentage"],"rows":rows}
    return out

def kmers(sequence,k):
    seq=nucleotides(sequence)
    if k.is_Integer is not True or not 1<=k<=min(8,len(seq)):raise ValueError("k entier de 1 à 8, inférieur ou égal à la longueur.")
    from collections import Counter
    k=int(k);counts=Counter(seq[i:i+k] for i in range(len(seq)-k+1))
    out=result(len(counts),["Comptage des sous-séquences chevauchantes de longueur k, sans circularisation ni regroupement des compléments inverses."])
    out["table"]={"headers":["Motif","Effectif"],"rows":[[a,str(n)] for a,n in sorted(counts.items(),key=lambda p:(-p[1],p[0]))]}
    return out

def population_modele(initial,rates,duration,steps,model):
    import math
    n=3 if model=="SIR" else 4
    if not isinstance(initial,list) or len(initial)!=n or not isinstance(rates,list) or len(rates)!=n-1:raise ValueError("Nombre de compartiments ou taux incorrect.")
    for v in initial:nonnegative(v,"population initiale")
    for v in rates:nonnegative(v,"taux")
    total=sum(initial);phys_real(total,"population totale",True);phys_real(duration,"durée",True)
    if steps.is_Integer is not True or not 1<=steps<=2000:raise ValueError("Nombre de pas entier de 1 à 2000.")
    total=float(total);end=float(duration);rates=list(map(float,rates));steps=int(steps);h=end/steps
    if not math.isfinite(total) or total<=0 or total>1e12 or not math.isfinite(end) or end<=0 or any(not math.isfinite(v) for v in rates) or h*max(rates)>0.25:raise ValueError("Pas trop grand ou données hors limites : augmenter le nombre de pas.")
    y=[float(v)/total for v in initial];points=[[[0,v*total]] for v in y]
    def derivative(v):
        if model=="SIR":
            a,i,r=v;beta,gamma=rates;infection=beta*a*i;recovery=gamma*i
            return [-infection,infection-recovery,recovery]
        a,e,i,r=v;beta,sigma,gamma=rates;infection=beta*a*i;progress=sigma*e;recovery=gamma*i
        return [-infection,infection-progress,progress-recovery,recovery]
    def add(a,b,f):return [x+f*z for x,z in zip(a,b)]
    for j in range(steps):
        k1=derivative(y);k2=derivative(add(y,k1,h/2));k3=derivative(add(y,k2,h/2));k4=derivative(add(y,k3,h))
        y=[v+h*(a+2*b+2*c+d)/6 for v,a,b,c,d in zip(y,k1,k2,k3,k4)]
        if any(not math.isfinite(v) or v< -1e-10 for v in y) or abs(sum(y)-1)>1e-8:raise ValueError("Intégration instable : réduire le pas.")
        for p,v in zip(points,y):p.append([(j+1)*h,v*total])
    labels=["S","I","R"] if n==3 else ["S","E","I","R"]
    infected=points[-2];peak=max(infected,key=lambda p:p[1])
    out=result(s.Matrix([s.Float(v*total,12) for v in y]),[f"Modèle compartimental {model} fermé, mélange homogène, taux constants ; intégration RK4 à pas fixe.",f"Pic infectieux parmi les points échantillonnés : {peak[1]:.6g} à t={peak[0]:.6g}.","Modèle illustratif sans estimation de paramètres, pas une prévision épidémiologique ou médicale."])
    out["curves"]=[{"label":name,"points":p} for name,p in zip(labels,points)]
    out["table"]={"headers":["Compartiment","Initial","Final"],"rows":[[name,str(a),f"{v*total:.8g}"] for name,a,v in zip(labels,initial,y)]}
    return out

def sir(initial,beta,gamma,duration,steps=s.Integer(300)):
    return population_modele(initial,[beta,gamma],duration,steps,"SIR")

def seir(initial,beta,sigma,gamma,duration,steps=s.Integer(300)):
    return population_modele(initial,[beta,sigma,gamma],duration,steps,"SEIR")

def lotka_volterra(initial,alpha,beta,delta,gamma,duration,steps=s.Integer(300)):
    if not isinstance(initial,list) or len(initial)!=2:raise ValueError("Deux populations initiales.")
    for v in initial:nonnegative(v,"population")
    for v in (alpha,beta,delta,gamma):nonnegative(v,"coefficient")
    t,x,y=s.symbols("t x y")
    out=ode_numeric([alpha*x-beta*x*y,delta*x*y-gamma*y],t,[x,y],s.S.Zero,initial,duration,steps,"Runge-Kutta 4")
    if any(v< -1e-9 for curve in out["curves"] for _,v in curve["points"]):raise ValueError("Population négative : réduire le pas.")
    out["steps"].append("Modèle de Lotka-Volterra idéal, sans capacité limite ; pas de prévision écologique réelle.")
    return out

def datation_fille(parent,daughter,half_life,initial_daughter=s.S.Zero):
    phys_real(parent,"isotope père restant",True);nonnegative(daughter,"isotope fils");nonnegative(initial_daughter,"isotope fils initial");phys_real(half_life,"demi-vie",True)
    if daughter<initial_daughter:raise ValueError("Quantité fille finale inférieure à l'initiale.")
    return result(s.simplify(half_life*s.log(1+(daughter-initial_daughter)/parent)/s.log(2)),["t=t½ ln(1+(D−D₀)/P)/ln 2.","Système fermé, une fille stable produite par désintégration, mêmes unités de quantité ; âge dans l'unité de la demi-vie."])

def distance_sismique(vp,vs,delay):
    phys_real(vp,"vitesse P",True);phys_real(vs,"vitesse S",True);nonnegative(delay,"retard S−P")
    if vp<=vs:raise ValueError("La vitesse P doit dépasser la vitesse S.")
    return result(vp*vs*delay/(vp-vs),["d=Δt/(1/vS−1/vP), trajet identique et vitesses constantes.","Vitesses km/s, retard s ; distance hypocentrale approchée, pas nécessairement distance épicentrale."],"km")

def energie_sismique(magnitude):
    real(magnitude,"magnitude")
    if not -2<=magnitude<=10:raise ValueError("Magnitude hors intervalle pédagogique.")
    return result(s.N(10**(s.Rational("1.5")*magnitude+s.Rational("4.8")),10),["Relation empirique approximative log₁₀(E/J)=1,5 M+4,8 ; magnitude de moment.","Ordre de grandeur de l'énergie radiée, non mesure exacte."],"J")

def flux_geothermique(conductivity,gradient):
    phys_real(conductivity,"conductivité thermique",True);real(gradient,"gradient")
    return result(conductivity*gradient,["Norme signée du flux sortant pour gradient de température positif vers la profondeur : q=k·gradient.","Conductivité W/(m·K), gradient K/km ; résultat en mW/m²."],"mW/m²")

def climat_equilibre(solar,albedo,emissivity=s.S.One):
    phys_real(solar,"irradiance solaire",True);probability(albedo);probability(emissivity)
    if emissivity==0:raise ValueError("Émissivité strictement positive.")
    sigma=s.Rational("5.670374419e-8");absorbed=solar*(1-albedo)/4
    value=(absorbed/(emissivity*sigma))**s.Rational(1,4)
    return result(s.N(value,10),["Bilan radiatif à zéro dimension : (1−A)S/4=εσT⁴.","Température d'équilibre effective d'un modèle gris homogène, sans dynamique atmosphérique ou océanique ; pas une prévision du climat."],"K")



# Référentiel 1.8 : valeurs numériques documentées, sans changement des symboles existants.
REFERENCE_CONSTANTS={
  "c": [
    "Vitesse de la lumière",
    "299792458",
    "m/s",
    "Exacte",
    "si"
  ],
  "h": [
    "Constante de Planck",
    "6.62607015e-34",
    "J·s",
    "Exacte",
    "si"
  ],
  "q_e": [
    "Charge élémentaire",
    "1.602176634e-19",
    "C",
    "Exacte",
    "si"
  ],
  "k_B": [
    "Constante de Boltzmann",
    "1.380649e-23",
    "J/K",
    "Exacte",
    "si"
  ],
  "NA": [
    "Constante d’Avogadro",
    "6.02214076e23",
    "mol⁻¹",
    "Exacte",
    "si"
  ],
  "nu_Cs": [
    "Fréquence hyperfine du césium 133",
    "9192631770",
    "Hz",
    "Exacte",
    "si"
  ],
  "K_cd": [
    "Efficacité lumineuse à 540 THz",
    "683",
    "lm/W",
    "Exacte",
    "si"
  ],
  "R": [
    "Constante molaire des gaz",
    "8.31446261815324",
    "J/(mol·K)",
    "Exacte",
    "nist"
  ],
  "G": [
    "Constante gravitationnelle",
    "6.67430e-11",
    "m³/(kg·s²)",
    "Mesurée",
    "nist"
  ],
  "m_e": [
    "Masse de l’électron",
    "9.1093837139e-31",
    "kg",
    "Mesurée",
    "nist"
  ],
  "g0": [
    "Pesanteur normale",
    "9.80665",
    "m/s²",
    "Convention",
    "nist"
  ],
  "sigma_SB": [
    "Constante de Stefan-Boltzmann",
    "5.670374419e-8",
    "W/(m²·K⁴)",
    "Arrondie",
    "nist"
  ],
  "hbar": [
    "Constante de Planck réduite",
    "1.054571817e-34",
    "J·s",
    "Arrondie",
    "nist"
  ]
}
REFERENCE_PLANETS={
  "Mercure": [
    "0.330",
    4879,
    5429,
    "3.7",
    "88.0",
    "57.9"
  ],
  "Vénus": [
    "4.87",
    12104,
    5243,
    "8.9",
    "224.7",
    "108.2"
  ],
  "Terre": [
    "5.97",
    12756,
    5514,
    "9.8",
    "365.2",
    "149.6"
  ],
  "Mars": [
    "0.642",
    6792,
    3934,
    "3.7",
    "687",
    "228"
  ],
  "Jupiter": [
    "1898",
    142984,
    1326,
    "23.1",
    "4331",
    "778.5"
  ],
  "Saturne": [
    "568",
    120536,
    687,
    "9.0",
    "10747",
    "1432"
  ],
  "Uranus": [
    "86.8",
    51118,
    1270,
    "8.7",
    "30589",
    "2867"
  ],
  "Neptune": [
    "102",
    49528,
    1638,
    "11.0",
    "59800",
    "4515"
  ]
}
def constante(symbol):
    if symbol not in REFERENCE_CONSTANTS:raise ValueError("Constante inconnue : c, h, q_e, k_B, NA, nu_Cs, K_cd, R, G, m_e, g0, sigma_SB, hbar.")
    name,value,unit,status,source=REFERENCE_CONSTANTS[symbol]
    return result(s.Rational(value),[name+" ; "+status+".","Valeur nominale : "+value+".","Source : BIPM (SI) ou NIST (CODATA 2022). Les valeurs mesurées et arrondies ne deviennent pas exactes parce que le moteur utilise une fraction."],unit)

def planete(name,field=None):
    import unicodedata
    def norm(v):return "".join(c for c in unicodedata.normalize("NFD",v.lower().strip()) if not unicodedata.combining(c))
    key=next((k for k in REFERENCE_PLANETS if norm(k)==norm(name)),None)
    if key is None:raise ValueError("Planète du Système solaire attendue.")
    mass,diam,density,g,period,distance=REFERENCE_PLANETS[key]
    values={"masse":(s.Rational(mass)*10**24,"kg"),"diametre":(s.Integer(diam),"km"),"densite":(s.Integer(density),"kg/m³"),"gravite":(s.Rational(g),"m/s²"),"periode":(s.Rational(period),"jours"),"distance":(s.Rational(distance)*10**6,"km")}
    steps=["NASA NSSDCA, Planetary Fact Sheet : valeurs arrondies, diamètre équatorial, gravité de référence. Distance moyenne au Soleil ; pas une éphéméride.","Sur les planètes géantes, gravité à un niveau conventionnel, pas à une surface solide."]
    if field is not None:
        if field not in values:raise ValueError("Champ : masse, diametre, densite, gravite, periode, distance.")
        v,unit=values[field];return result(v,steps,unit)
    out=result(key,steps)
    out["table"]={"headers":["Propriété","Valeur nominale","Unité"],"rows":[[k,str(v),u] for k,(v,u) in values.items()]}
    return out



# Solveur d'énoncés contrôlés : aucune interprétation libre des valeurs non reconnues.
# Toutes les entrées sont étiquetées ; aucun nombre ou unité implicite n'est inventé.
PROBLEM_FIELDS={
    "masse":("kg","m"),"vitesse":("m/s","v"),"acceleration":("m/s^2","a"),
    "force":("N","F"),"poids":("N","P"),"gravite":("m/s^2","g"),
    "distance":("m","d"),"duree":("s","t"),"energie cinetique":("J","E"),
    "tension":("V","U"),"resistance":("ohm","R"),"intensite":("A","I"),
    "puissance":("W","P"),"energie electrique":("J","E"),
    "quantite de matiere":("mol","n"),"volume":("L","V"),"concentration":("mol/L","C"),
    "masse molaire":("g/mol","M"),"masse solute":("g","m"),
    "frequence":("Hz","f"),"longueur d'onde":("m","lam"),
    "masse volumique":("kg/m^3","rho"),"volume objet":("m^3","V"),
    "chaleur":("J","Q"),"capacite thermique massique":("J/(kg*K)","cp"),
    "variation de temperature":("K","dT"),
}
# Formules explicites : chaque règle calcule une seule cible à partir de données connues.
# Le catalogue est volontairement acyclique lors d'une recherche (profondeur bornée).
PROBLEM_RULES=[
    ("force",("masse","acceleration"),"F = m × a",lambda m,a:m*a),
    ("masse",("force","acceleration"),"m = F/a",lambda f,a:f/a),
    ("acceleration",("force","masse"),"a = F/m",lambda f,m:f/m),
    ("poids",("masse","gravite"),"P = m × g",lambda m,g:m*g),
    ("vitesse",("distance","duree"),"v = d/t (vitesse moyenne ; constante si utilisée pour Ec)",lambda d,t:d/t),
    ("distance",("vitesse","duree"),"d = v × t",lambda v,t:v*t),
    ("duree",("distance","vitesse"),"t = d/v",lambda d,v:d/v),
    ("energie cinetique",("masse","vitesse"),"Ec = ½mv²",lambda m,v:m*v*v/2),
    ("tension",("resistance","intensite"),"U = R × I",lambda r,i:r*i),
    ("resistance",("tension","intensite"),"R = U/I",lambda u,i:u/i),
    ("intensite",("tension","resistance"),"I = U/R",lambda u,r:u/r),
    ("puissance",("tension","intensite"),"P = U × I (continu)",lambda u,i:u*i),
    ("energie electrique",("puissance","duree"),"E = P × t (puissance constante)",lambda p,t:p*t),
    ("quantite de matiere",("masse solute","masse molaire"),"n = m/M",lambda m,M:m/M),
    ("concentration",("quantite de matiere","volume"),"C = n/V",lambda n,v:n/v),
    ("quantite de matiere",("concentration","volume"),"n = C × V",lambda c,v:c*v),
    ("volume",("quantite de matiere","concentration"),"V = n/C",lambda n,c:n/c),
    ("masse solute",("quantite de matiere","masse molaire"),"m = n × M",lambda n,M:n*M),
    ("longueur d'onde",("vitesse","frequence"),"λ = v/f",lambda v,f:v/f),
    ("frequence",("vitesse","longueur d'onde"),"f = v/λ",lambda v,l:v/l),
    ("masse volumique",("masse","volume objet"),"ρ = m/V",lambda m,v:m/v),
    ("chaleur",("masse","capacite thermique massique","variation de temperature"),"Q = m × cp × ΔT (sans changement de phase)",lambda m,cp,t:m*cp*t),
]
PROBLEM_ALIASES={"temps":"duree","durée":"duree","masse du solute":"masse solute","courant":"intensite","intensite du courant":"intensite","longueur onde":"longueur d'onde","delta t":"variation de temperature","volume de solution":"volume","vitesse moyenne":"vitesse"}
def problem_norm(text):
    import unicodedata
    text="".join(c for c in unicodedata.normalize("NFD",text.lower().replace("’","'")) if not unicodedata.combining(c))
    return " ".join(text.strip().split())

def problem_field(text):
    key=problem_norm(text)
    key=PROBLEM_ALIASES.get(key,key)
    if key not in PROBLEM_FIELDS:raise ValueError("Grandeur non reconnue : "+text+". Voir les exemples du solveur.")
    return key

def problem_convert(value,unit,target):
    unit=unit.strip().replace("−","-").replace("°C","degC")
    if unit=="%":unit="pct"
    if target.strip()=="%":target="pct"
    aliases={"litre":"L","litres":"L","l":"L","ml":"mL","km/h":"km/h","kΩ":"kohm","kΩ":"kohm","Ω":"ohm","ohms":"ohm","seconde":"s","secondes":"s","minutes":"min","heure":"h","heures":"h","kg/m³":"kg/m^3"}
    unit=aliases.get(unit,unit)
    # Δ°C = ΔK, uniquement pour une différence de température.
    if unit=="degC" and target=="K":unit="K"
    a,da=unit_parse(unit);b,db=unit_parse(target)
    if da!=db:raise ValueError(f"Unité incompatible : {unit} ne correspond pas à {target}.")
    return s.simplify(value*a/b)

def problem_value(number):
    literal=nat_number(number)
    exponent=re.search(r"[eE]([+-]?\d+)$",literal)
    if len(literal)>80 or (exponent and abs(int(exponent[1]))>100):raise ValueError("Valeur hors limites.")
    return s.Rational(literal)

def problem_domain(key,value):
    real(value,key)
    if key in ("fraction restante","frequence relative") and not 0<=value<=1:raise ValueError(key+" doit être comprise entre 0 et 1.")
    if key=="fraction restante" and value==0:raise ValueError("Fraction restante strictement positive.")
    if key in ("effectif total","effectif observe") and value.is_Integer is not True:raise ValueError("Effectif entier requis.")
    if key in ("volume initial","volume final","surface","periode","demi vie","effectif total") and value<=0:raise ValueError(key+" doit être strictement positif.")
    if key in ("force","acceleration","tension","intensite","puissance","energie electrique","chaleur","variation de temperature"):return
    if key in ("masse","masse molaire","volume","volume objet","resistance","duree","frequence","longueur d'onde","capacite thermique massique","gravite") and value<=0:raise ValueError(key+" doit être strictement positif.")
    if value<0:raise ValueError(key+" doit être positif ou nul.")

def problem_solve(target,known):
    def derive(key,trail,depth):
        if key in known:return known[key],[]
        if key in trail or depth>=5:return None
        candidates=[]
        for dest,deps,formula,fn in PROBLEM_RULES:
            if dest!=key:continue
            children=[derive(dep,trail|{key},depth+1) for dep in deps]
            if any(child is None for child in children):continue
            vals=[child[0] for child in children]
            try:
                value=s.simplify(fn(*vals));problem_domain(key,value)
            except (ValueError,TypeError,ZeroDivisionError):continue
            chain=[]
            for _,steps in children:
                for step in steps:
                    if step[0] not in [v[0] for v in chain]:chain.append(step)
            chain.append((key,formula,deps,vals,value))
            candidates.append((value,chain))
        if not candidates:return None
        if any(s.simplify(v-candidates[0][0])!=0 for v,_ in candidates):raise ValueError("Données contradictoires pour "+key+".")
        return min(candidates,key=lambda v:len(v[1]))
    # Contrôler les relations entièrement renseignées, puis la cible.
    for dest,deps,formula,fn in PROBLEM_RULES:
        if dest in known and all(dep in known for dep in deps):
            # Une relation inverse peut être indéterminée (0/0) alors que la relation directe est satisfaite.
            try:value=s.simplify(fn(*(known[dep] for dep in deps)))
            except ZeroDivisionError:continue
            if value.is_finite is not True:continue
            if s.simplify(value-known[dest])!=0:raise ValueError("Données incompatibles avec "+formula+".")
    answer=derive(target,set(),0)
    if answer is None:
        alternatives=[" + ".join(dep for dep in deps if dep not in known) for dest,deps,_,_ in PROBLEM_RULES if dest==target]
        raise ValueError("Données insuffisantes ou solution non admissible pour "+target+". Données directes possibles : "+" ; ou ".join(alternatives or ["aucune règle disponible"])+".")
    return answer

def probleme(text):
    if not isinstance(text,str) or not text.strip() or len(text)>450:raise ValueError("Énoncé de 1 à 450 caractères.")
    parts=[p.strip().rstrip(".?!").strip() for p in text.replace("’","'").split(";")]
    first=re.fullmatch(r"(?:calcule|calculer|trouve|détermine|déterminer)\s+(?:(?:la|le|l')\s*)?(.+?)(?:\s+en\s+(.+))?",parts[0],re.I)
    if not first:raise ValueError("Format : Calcule [grandeur] ; [grandeur] = [nombre] [unité] ; …")
    target=problem_field(first[1]);target_unit=PROBLEM_FIELDS[target][0];output_unit=first[2] or target_unit
    known={};rows=[];conversions=[]
    for clause in parts[1:]:
        # Données issues du référentiel : une planète ou une molécule explicitement nommée.
        planet_match=re.fullmatch(r"(?:sur|plan[eè]te\s*=)\s+(.+)",clause,re.I)
        molecule_match=re.fullmatch(r"(?:solut[eé]|mol[eé]cule)\s*=\s*([A-Za-z0-9()]+)",clause,re.I)
        if planet_match:
            ref=planete(planet_match[1],"gravite")
            key="gravite";value=parse(ref["text"]);unit="m/s^2";raw=planet_match[1]+" (NASA, valeur arrondie)"
        elif molecule_match:
            key="masse molaire";raw=molecule_match[1];unit="g/mol";value=parse(masse(raw)["text"])
        else:
            m=re.fullmatch(r"(.+?)\s*=\s*("+NAT_NUMBER+r")\s+(.+)",clause)
            if not m:raise ValueError("Donnée non reconnue : "+clause+". Écrire grandeur = nombre unité.")
            key=problem_field(m[1]);raw=m[2];unit=m[3];value=problem_convert(problem_value(raw),unit,PROBLEM_FIELDS[key][0])
        problem_domain(key,value)
        if key in known and known[key]!=value:raise ValueError("Deux valeurs différentes pour "+key+".")
        known[key]=value
        rows.append([key,raw+" "+unit,str(value)+" "+PROBLEM_FIELDS[key][0]])
    if not known:raise ValueError("Ajouter des données après un point-virgule, avec unités.")
    if "volume initial" in known and "volume final" in known and known["volume final"]<known["volume initial"]:raise ValueError("Dilution : le volume final doit être au moins égal au volume initial.")
    if "effectif observe" in known and "effectif total" in known and known["effectif observe"]>known["effectif total"]:raise ValueError("Effectif observé supérieur à l’effectif total.")
    if target in known:raise ValueError("La grandeur cherchée est déjà fournie ; préciser l'inconnue.")
    value,chain=problem_solve(target,known)
    if target=="volume final" and "volume initial" in known and value<known["volume initial"]:raise ValueError("Ce résultat correspond à une concentration, pas à une dilution.")
    if target=="volume initial" and "volume final" in known and value>known["volume final"]:raise ValueError("Ce résultat ne correspond pas à une dilution.")
    final=problem_convert(value,target_unit,output_unit)
    steps=["Identifier l'inconnue : "+target+".","Convertir chaque donnée vers l'unité utilisée par sa relation."]
    for key,formula,deps,vals,answer in chain:
        steps.append(formula+" ; "+", ".join(f"{d} = {v} {PROBLEM_FIELDS[d][0]}" for d,v in zip(deps,vals))+f" ; {key} = {answer} {PROBLEM_FIELDS[key][0]}.")
    used={dep for _,_,deps,_,_ in chain for dep in deps}
    unused=[k for k in known if k not in used]
    if unused:steps.append("Données non utilisées dans la chaîne retenue : "+", ".join(unused)+".")
    if output_unit!=target_unit:steps.append(f"Convertir {value} {target_unit} en {output_unit} : {final}.")
    steps.append("Modèle scolaire : vitesse moyenne, forces et grandeurs scalaires, circuit continu idéal, hypothèses des formules indiquées. Vérifier la pertinence du modèle.")
    out=lesson(final,steps,["Repérer les données et leurs dimensions.","Chercher une relation reliant l'inconnue aux données disponibles."],["Dimensions des données et de l'unité demandée vérifiées.","Les relations entièrement renseignées et définies ont été contrôlées."],output_unit)
    out["table"]={"headers":["Donnée identifiée","Saisie","Valeur utilisée"],"rows":rows}
    out["interpreted"]="Solveur d'énoncés : "+target+" ; "+" → ".join(k for k,_,_,_,_ in chain)
    return out



def phrase_scientifique(text):
    # Reconnaissance stricte de phrases complètes. Rien n'est extrait d'un texte partiel.
    text=" ".join(text.strip().replace("’","'").split()).rstrip("?!").rstrip(".").strip()
    number="("+NAT_NUMBER+")"
    # Les unités ne sont pas normalisées en minuscules : mA et MA ne sont pas synonymes.
    u=r"([^\s;,.!?]+)"
    match=re.fullmatch(r"(?:un objet|un mobile|une voiture) de "+number+r"\s+"+u+r" (?:se déplace|roule) à "+number+r"\s+"+u+r"\.\s*(?:quelle est son énergie cinétique|calcule son énergie cinétique)",text,re.I)
    if match:return probleme(f"Calcule énergie cinétique ; masse = {match[1]} {match[2]} ; vitesse = {match[3]} {match[4]}")
    match=re.fullmatch(r"(?:un objet|un mobile|une voiture) parcourt "+number+r"\s+"+u+r" en "+number+r"\s+"+u+r"\.\s*(?:quelle est sa vitesse moyenne|calcule sa vitesse moyenne)(?: en "+u+r")?",text,re.I)
    if match:return probleme(f"Calcule vitesse en {match[5] or 'm/s'} ; distance = {match[1]} {match[2]} ; durée = {match[3]} {match[4]}")
    match=re.fullmatch(r"(?:une résistance|un résistor) de "+number+r"\s+"+u+r" est soumis(?:e)? à une tension de "+number+r"\s+"+u+r"\.\s*(?:quelle est l'intensité|calcule l'intensité)(?: en "+u+r")?",text,re.I)
    if match:return probleme(f"Calcule intensité en {match[5] or 'A'} ; résistance = {match[1]} {match[2]} ; tension = {match[3]} {match[4]}")
    match=re.fullmatch(r"quel est le poids d'un objet de "+number+r"\s+"+u+r" sur (.+)",text,re.I)
    if match:return probleme(f"Calcule poids ; masse = {match[1]} {match[2]} ; sur {match[3]}")
    match=re.fullmatch(r"quelle est la (masse|gravité|période orbitale|densité) (?:de |sur |d')(.+)",text,re.I)
    if match:
        name=match[2].strip();field={"masse":"masse","gravite":"gravite","periode orbitale":"periode","densite":"densite"}[problem_norm(match[1])]
        out=planete(name,field);out["interpreted"]="planete("+nat_quote(name)+","+nat_quote(field)+")";return out
    return None


# 2.1 : valeurs nominales communes au référentiel et au moteur.
MASSES.clear()
MASSES.update({"H":"1.0080","He":"4.0026","Li":"6.94","Be":"9.0122","B":"10.81","C":"12.011","N":"14.007","O":"15.999","F":"18.998","Ne":"20.180","Na":"22.990","Mg":"24.305","Al":"26.982","Si":"28.085","P":"30.974","S":"32.06","Cl":"35.45","Ar":"39.95","K":"39.098","Ca":"40.078","Sc":"44.956","Ti":"47.867","V":"50.942","Cr":"51.996","Mn":"54.938","Fe":"55.845","Co":"58.933","Ni":"58.693","Cu":"63.546","Zn":"65.38","Ga":"69.723","Ge":"72.630","As":"74.922","Se":"78.971","Br":"79.904","Kr":"83.798","Rb":"85.468","Sr":"87.62","Y":"88.906","Zr":"91.222","Nb":"92.906","Mo":"95.95","Ru":"101.07","Rh":"102.91","Pd":"106.42","Ag":"107.87","Cd":"112.41","In":"114.82","Sn":"118.71","Sb":"121.76","Te":"127.60","I":"126.90","Xe":"131.29","Cs":"132.91","Ba":"137.33","La":"138.91","Ce":"140.12","Pr":"140.91","Nd":"144.24","Sm":"150.36","Eu":"151.96","Gd":"157.25","Tb":"158.93","Dy":"162.50","Ho":"164.93","Er":"167.26","Tm":"168.93","Yb":"173.05","Lu":"174.97","Hf":"178.49","Ta":"180.95","W":"183.84","Re":"186.21","Os":"190.23","Ir":"192.22","Pt":"195.08","Au":"196.97","Hg":"200.59","Tl":"204.38","Pb":"207.2","Bi":"208.98","Th":"232.04","Pa":"231.04","U":"238.03"})

# Phase 4 : résolution rationnelle avec conservation du domaine de la saisie.
def rational_input(text,x):
    if not isinstance(x,s.Symbol) or not isinstance(text,str) or not 1<=len(text)<=180:raise ValueError("Expression rationnelle textuelle et variable attendues.")
    text=text.strip().replace("^","**").replace("−","-").replace("×","*").replace("÷","/")
    tree=ast.parse(text,mode="eval")
    if sum(1 for _ in ast.walk(tree))>80:raise ValueError("Expression rationnelle trop complexe.")
    excluded=s.S.EmptySet
    def zeros(expr):
        nonlocal excluded
        num=s.cancel(expr).as_numer_denom()[0]
        if num==0:raise ValueError("Dénominateur identiquement nul.")
        p=s.Poly(num,x)
        if p.degree()>6:raise ValueError("Degré maximal 6.")
        excluded=s.Union(excluded,s.solveset(num,x,domain=s.S.Reals))
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            raw=ast.get_source_segment(text,n)
            if len(raw)>25 or re.search(r"[eE]",raw):raise ValueError("Constante décimale simple attendue.")
            return s.Rational(raw)
        if isinstance(n,ast.Name) and n.id==str(x):return x
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            v=visit(n.operand);return -v if isinstance(n.op,ast.USub) else v
        if isinstance(n,ast.BinOp) and type(n.op) in OPS:
            a,b=visit(n.left),visit(n.right)
            if isinstance(n.op,ast.Div):zeros(b)
            if isinstance(n.op,ast.Pow):
                if b.is_Integer is not True or abs(b)>6:raise ValueError("Puissance entière entre −6 et 6.")
                if b<0:zeros(a)
            if isinstance(n.op,ast.Pow) and a.is_Rational and abs(int(b))*(int(abs(a.p)).bit_length()+int(a.q).bit_length())>12000:raise ValueError("Coefficient trop volumineux.")
            out=s.cancel(OPS[type(n.op)](a,b))
            num,den=out.as_numer_denom()
            for z in (num,den):
                p=s.Poly(z,x)
                if p.degree()>6:raise ValueError("Degré maximal 6 à chaque étape.")
                if any(not v.is_Rational or int(abs(v.p)).bit_length()+int(v.q).bit_length()>12000 for v in p.coeffs()):raise ValueError("Coefficients rationnels de taille limitée.")
            return out
        raise ValueError("Expression rationnelle : nombres, variable, parenthèses et opérations arithmétiques uniquement.")
    expr=visit(tree.body)
    return expr,excluded

def equation_rationnelle(lhs,rhs,x):
    a,ex1=rational_input(lhs,x);b,ex2=rational_input(rhs,x)
    excluded=s.Union(ex1,ex2);domain=s.Complement(s.S.Reals,excluded)
    num,den=s.cancel(a-b).as_numer_denom()
    roots=s.solveset(num,x,domain=domain)
    out=lesson(roots,[f"Domaine de la saisie : R privé de {excluded}.",f"Ramener au même membre : ({num})/({den}) = 0.",f"Résoudre le numérateur nul : {num} = 0.",f"Intersections avec le domaine autorisé : {roots}."],["Identifier tous les dénominateurs avant de simplifier.","Une fraction est nulle si son numérateur est nul et son dénominateur non nul."],["Les exclusions des deux membres sont conservées avant simplification."])
    out["table"]={"headers":["Élément","Valeur"],"rows":[["Valeurs interdites",str(excluded)],["Domaine",str(domain)],["Solutions",str(roots)]]}
    return out

def inequation_rationnelle(lhs,op,rhs,x):
    a,ex1=rational_input(lhs,x);b,ex2=rational_input(rhs,x)
    operators={"<":s.Lt,"<=":s.Le,">":s.Gt,">=":s.Ge,"!=":s.Ne}
    if op not in operators:raise ValueError("Opérateur <, <=, >, >= ou !=.")
    f=s.cancel(a-b);domain=s.Complement(s.S.Reals,s.Union(ex1,ex2))
    t=s.Dummy("t",real=True);relation=operators[op](f.subs(x,t),0)
    roots=s.S.Reals if relation==s.true else s.EmptySet if relation==s.false else s.solve_univariate_inequality(relation,t,relational=False)
    roots=s.Intersection(roots,domain)
    return lesson(roots,[f"Domaine avant simplification : {domain}.",f"Étudier le signe de {f} {op} 0.",f"Intersection avec le domaine initial : {roots}."],["Repérer les zéros et les pôles, puis étudier les signes."],["Les valeurs interdites de la saisie restent exclues."])

def systeme_lineaire(equations,variables):
    if not isinstance(equations,list) or not 1<=len(equations)<=8 or not isinstance(variables,list) or not 1<=len(variables)<=5 or any(not isinstance(v,s.Symbol) for v in variables) or len(set(variables))!=len(variables):raise ValueError("1 à 8 expressions égales à zéro, 1 à 5 inconnues distinctes.")
    if any(not isinstance(e,s.Expr) or e.free_symbols-set(variables) for e in equations):raise ValueError("Expressions à coefficients numériques uniquement.")
    try:a,b=s.linear_eq_to_matrix(equations,variables)
    except Exception as error:raise ValueError("Système non linéaire ou non pris en charge.") from error
    for v in list(a)+list(b):real(v,"coefficient")
    augmented=a.row_join(b);reduced,pivots=augmented.rref()
    roots=s.linsolve((a,b),variables)
    rank=a.rank();rank_aug=augmented.rank()
    status="incompatible" if rank<rank_aug else "unique" if rank==len(variables) else "paramétré"
    out=lesson(roots,[f"Construire [A|b] : {augmented}.",f"Forme échelonnée réduite : {reduced}.",f"Rang A = {rank} ; rang augmenté = {rank_aug}.",f"Système {status}.",f"Solutions dans l'ordre {variables} : {roots}."],["Écrire chaque équation sous la forme ax+by+…=c.","Comparer les rangs après élimination."],["Les expressions sont celles obtenues après simplification ; les domaines initiaux doivent être contrôlés séparément."])
    out["table"]={"headers":["Diagnostic","Valeur"],"rows":[["Inconnues",", ".join(map(str,variables))],["Rang",str(rank)],["Rang augmenté",str(rank_aug)],["Type",status],["Solutions",str(roots)]]}
    return out

def systeme_quadratique(equations,variables):
    if not isinstance(equations,list) or len(equations)!=2 or not isinstance(variables,list) or len(variables)!=2 or any(not isinstance(v,s.Symbol) for v in variables) or variables[0]==variables[1]:raise ValueError("Deux équations et deux inconnues distinctes.")
    for expr in equations:
        if not isinstance(expr,s.Expr) or expr.free_symbols-set(variables):raise ValueError("Coefficients numériques attendus.")
        p=s.Poly(expr,*variables)
        if p.total_degree()>2:raise ValueError("Degré total maximal 2.")
        for v in p.coeffs():
            if v.is_Rational is not True:raise ValueError("Coefficients rationnels requis.")
    gb=s.groebner(equations,*variables)
    if list(gb)==[1]:roots=s.EmptySet
    elif not gb.is_zero_dimensional:raise ValueError("Système à dimension positive : utiliser une paramétrisation spécialisée.")
    else:
        raw=s.solve_poly_system(equations,*variables,strict=True)
        if raw is None:raise ValueError("Solutions explicites non disponibles.")
        if any(any(v.is_real is None for v in root) for root in raw):raise ValueError("Réalité de certaines racines indéterminée.")
        roots=s.FiniteSet(*(s.Tuple(*root) for root in raw if all(v.is_real is True for v in root)))
    checks=[]
    for root in roots:
        residuals=[s.simplify(e.subs(dict(zip(variables,root)),simultaneous=True)) for e in equations]
        if any(r!=0 for r in residuals):raise ValueError("Vérification symbolique des solutions non concluante.")
        checks.append(f"{root} : résidus nuls.")
    return lesson(roots,[f"Base de Gröbner : {list(gb)}.","Résoudre le système polynomial de dimension zéro, puis retenir uniquement les solutions réelles.",f"Solutions dans l'ordre {variables} : {roots}."],["Éliminer une inconnue, résoudre puis substituer."],checks or ["Aucune solution réelle trouvée dans le système traité."])

def reaction_masses(equation,masses):
    left,right,coefs,_=split_reaction(equation)
    formulas=left+right
    if not isinstance(masses,list) or len(masses)!=len(formulas):raise ValueError("Une masse initiale en grammes par espèce, produits compris.")
    molar=[]
    for formula,m in zip(formulas,masses):
        nonnegative(m,"masse initiale")
        counts,charge=species(formula)
        if not counts or charge or any(k not in MASSES for k in counts):raise ValueError("Espèces moléculaires neutres avec masses atomiques disponibles uniquement.")
        molar.append(sum(s.Rational(MASSES[k])*n for k,n in counts.items()))
    initial=[m/M for m,M in zip(masses,molar)]
    signed=[-c if i<len(left) else c for i,c in enumerate(coefs)]
    xi=min(n/(-a) for n,a in zip(initial,signed) if a<0)
    final=[n+a*xi for n,a in zip(initial,signed)]
    final_m=[n*M for n,M in zip(final,molar)]
    limiting=[formula for formula,a,n in zip(formulas,signed,final) if a<0 and n==0]
    out=lesson(xi,["Équilibrer : "+equilibre_chimie(equation)["text"]+".","Calculer les masses molaires, puis n = m/M.",f"Avancement maximal ξ = {xi} mol ; réactifs limitants : {', '.join(limiting)}.","Calculer les masses finales à partir de nᵢ = nᵢ₀ + νᵢξ."],["Convertir toutes les masses en quantités de matière.","Comparer nᵢ₀/|νᵢ| pour les réactifs."],[f"Bilan des masses : {s.simplify(sum(final_m)-sum(masses))} g (valeurs nominales)."],"mol")
    out["table"]={"headers":["Espèce","M (g/mol)","n initial (mol)","n final (mol)","m final (g)"],"rows":[[a,str(b),str(c),str(d),str(e)] for a,b,c,d,e in zip(formulas,molar,initial,final,final_m)]}
    return out

def problemes(text):
    if not isinstance(text,str) or len(text)>450:raise ValueError("Énoncé de 450 caractères maximum.")
    head,sep,tail=text.partition(";")
    if not sep:raise ValueError("Format : Calcule grandeur | grandeur ; données.")
    first=re.fullmatch(r"\s*(?:calcule|calculer|trouve|détermine|déterminer)\s+(.+)",head,re.I)
    if not first:raise ValueError("Commencer par Calcule.")
    targets=[t.strip() for t in first[1].split("|")]
    if not 2<=len(targets)<=4 or any(not t for t in targets):raise ValueError("Deux à quatre cibles séparées par |.")
    rows=[];steps=[];checks=[]
    for target in targets:
        out=probleme("Calcule "+target+" ; "+tail)
        rows.append([target,out["text"],out["unit"]])
        steps.append("Objectif : "+target)
        steps.extend(out["steps"])
        checks.extend(out.get("checks",[]))
    result0=lesson("Résolution de "+str(len(targets))+" objectifs",steps,["Résoudre d'abord les grandeurs intermédiaires utiles aux autres cibles."],list(dict.fromkeys(checks)))
    result0["table"]={"headers":["Objectif","Résultat","Unité"],"rows":rows}
    return result0

def reponse_numerique(expected,answer,source,target,tolerance=s.Rational("0.001")):
    real(expected,"valeur attendue");real(answer,"réponse");nonnegative(tolerance,"tolérance relative")
    if tolerance>s.Rational("0.1"):raise ValueError("Tolérance relative maximale de 10 %.")
    converted=problem_convert(answer,source,target)
    delta=s.Abs(converted-expected)
    limit=tolerance*s.Abs(expected)
    status=bool(delta<=limit)
    out=lesson("Correct" if status else "À corriger",[f"Réponse convertie : {converted} {target}.",f"Valeur de référence : {expected} {target}.",f"Écart absolu : {delta} ; seuil : {limit}."],["Vérifier les unités et conserver la précision jusqu'à la fin."],["Tolérance relative explicite ; valeur de référence nulle : égalité exacte."])
    out["correct"]=status
    return out


PROBLEM_FIELDS.update({
    "volume initial":("L","Vi"),"volume final":("L","Vf"),
    "concentration initiale":("mol/L","Ci"),"concentration finale":("mol/L","Cf"),
    "pression":("Pa","p"),"surface":("m^2","S"),"profondeur":("m","z"),
    "pression reference":("Pa","p0"),"duree aller retour":("s","dt"),
    "periode":("s","T"),"charge electrique":("C","q"),
    "hauteur":("m","h"),"energie potentielle":("J","Ep"),
    "fraction restante":("1","f"),"demi vie":("s","t12"),"age isotopique":("s","age"),
    "effectif total":("1","N"),"effectif observe":("1","nobs"),"frequence relative":("1","pobs"),
})
PROBLEM_ALIASES.update({"pression de reference":"pression reference","temps aller retour":"duree aller retour","demi-vie":"demi vie","age":"age isotopique","masse volumique du fluide":"masse volumique"})
PROBLEM_RULES.extend([
    ("concentration finale",("concentration initiale","volume initial","volume final"),"Cf = Ci × Vi/Vf (dilution sans perte)",lambda c,vi,vf:c*vi/vf),
    ("concentration initiale",("concentration finale","volume initial","volume final"),"Ci = Cf × Vf/Vi",lambda c,vi,vf:c*vf/vi),
    ("volume final",("concentration initiale","volume initial","concentration finale"),"Vf = Ci × Vi/Cf",lambda ci,vi,cf:ci*vi/cf),
    ("volume initial",("concentration finale","volume final","concentration initiale"),"Vi = Cf × Vf/Ci",lambda cf,vf,ci:cf*vf/ci),
    ("pression",("force","surface"),"p = F/S (force normale uniforme)",lambda f,a:f/a),
    ("force",("pression","surface"),"F = p × S (force normale uniforme)",lambda p,a:p*a),
    ("surface",("force","pression"),"S = F/p",lambda f,p:f/p),
    ("pression",("pression reference","masse volumique","gravite","profondeur"),"p = p₀ + ρgz (fluide incompressible au repos)",lambda p,r,g,z:p+r*g*z),
    ("profondeur",("pression","pression reference","masse volumique","gravite"),"z = (p−p₀)/(ρg)",lambda p,p0,r,g:(p-p0)/(r*g)),
    ("profondeur",("vitesse","duree aller retour"),"z = v × Δt/2 (écho, vitesse constante)",lambda v,t:v*t/2),
    ("periode",("frequence",),"T = 1/f",lambda f:1/f),
    ("frequence",("periode",),"f = 1/T",lambda t:1/t),
    ("charge electrique",("intensite","duree"),"q = I × t (courant constant)",lambda i,t:i*t),
    ("energie potentielle",("masse","gravite","hauteur"),"Ep = mgh (champ uniforme, référence h=0)",lambda m,g,h:m*g*h),
    ("age isotopique",("fraction restante","demi vie"),"âge = −t½ ln(f)/ln(2) (système fermé)",lambda f,t:-t*s.log(f)/s.log(2)),
    ("fraction restante",("age isotopique","demi vie"),"f = 2^(−âge/t½)",lambda t,h:2**(-t/h)),
    ("frequence relative",("effectif observe","effectif total"),"fréquence = n/N",lambda n,N:n/N),
    ("effectif observe",("frequence relative","effectif total"),"n = fréquence × N",lambda f,N:f*N),
])

# Unités supplémentaires ; année julienne conventionnelle, et pourcentage sans dimension.
unit("an",31557600,UNITS["s"][1])
unit("ka",31557600000,UNITS["s"][1])
unit("Ma",31557600000000,UNITS["s"][1])
unit("pct","0.01",D0)

def corriger_exercice(command,answer,source,target,kind="numerique"):
    if not isinstance(command,str) or not isinstance(answer,str) or len(command)>450 or len(answer)>180:raise ValueError("Commande ou réponse trop longue.")
    if kind=="polynome":
        reference=calculate(command)
        expected=parse(reference["text"]);provided=parse(answer)
        if not isinstance(expected,s.Expr) or not isinstance(provided,s.Expr) or (expected.free_symbols|provided.free_symbols)-{s.Symbol("x")}:raise ValueError("Réponse polynomiale en x attendue.")
        for expr in (expected,provided):
            if expr.is_polynomial(s.Symbol("x")) is not True:raise ValueError("Polynôme attendu.")
        # Restriction supplémentaire : la grammaire rationnelle conserve les éventuels trous de domaine.
        supplied,excluded=rational_input(answer,s.Symbol("x"))
        if excluded!=s.EmptySet:raise ValueError("La réponse contient une valeur interdite.")
        ok=s.expand(expected-supplied)==0
        out=lesson("Correct" if ok else "À corriger",["Comparer les coefficients des deux polynômes après développement."],["Développer et réduire les termes de même degré."],["Équivalence polynomiale exacte."])
        out["correct"]=bool(ok)
        return out
    if kind!="numerique":raise ValueError("Type de réponse inconnu.")
    expected=calculate(command)
    v=parse(expected["text"])
    if not isinstance(v,s.Expr) or v.free_symbols:raise ValueError("Résultat de référence non scalaire.")
    # La réponse est une expression arithmétique numérique, sans appel de fonction.
    a,excluded=rational_input(answer,s.Symbol("x"))
    if a.free_symbols or excluded!=s.EmptySet:raise ValueError("Réponse numérique attendue.")
    if expected.get("unit"):
        v=problem_convert(v,expected["unit"],target)
    return reponse_numerique(v,a,source,target,s.Rational("0.001"))


FUNCTIONS={
    "corriger_exercice":corriger_exercice,
    "equation_rationnelle":equation_rationnelle,"inequation_rationnelle":inequation_rationnelle,"systeme_lineaire":systeme_lineaire,"systeme_quadratique":systeme_quadratique,"reaction_masses":reaction_masses,"problemes":problemes,"reponse_numerique":reponse_numerique,
    "probleme":probleme,
    "constante":constante,"planete":planete,
    "alignement":alignement,"orf":orf,"proteine":proteine,"kmers":kmers,
    "sir":sir,"seir":seir,"lotka_volterra":lotka_volterra,"datation_fille":datation_fille,
    "distance_sismique":distance_sismique,"energie_sismique":energie_sismique,"flux_geothermique":flux_geothermique,"climat_equilibre":climat_equilibre,
    "molecule":molecule,"molecule_nom":molecule_nom,"insaturation":insaturation,"isomeres_formule":isomeres_formule,
    "solubilite":solubilite,"solubilite_ion_commun":solubilite_ion_commun,"gibbs":gibbs,
    "constante_equilibre":constante_equilibre,"van_t_hoff":van_t_hoff,"arrhenius":arrhenius,"cinetique_ordre":cinetique_ordre,
    "impedance_rlc":impedance_rlc,"circuit_noeuds":circuit_noeuds,"puissance_ac":puissance_ac,
    "coulomb":coulomb,"champ_electrique":champ_electrique,"force_lorentz":force_lorentz,"induction":induction,
    "hydrostatique":hydrostatique,"archimede":archimede,"bernoulli":bernoulli,"reynolds":reynolds,"poiseuille":poiseuille,
    "carnot":carnot,"travail_isotherme":travail_isotherme,"vis_viva":vis_viva,"energie_relativiste":energie_relativiste,
    "puits_quantique":puits_quantique,"propagation":propagation,
    "produit_scalaire":produit_scalaire,"produit_vectoriel":produit_vectoriel,"produit_mixte":produit_mixte,
    "distance_points":distance_points,"angle_vecteurs":angle_vecteurs,"projection":projection,
    "droite_intersection":droite_intersection,"plan_droite":plan_droite,"plans_intersection":plans_intersection,
    "distance_plan":distance_plan,"distance_droite":distance_droite,"cercle":cercle,"sphere":sphere,
    "conique":conique,"rotation2d":rotation2d,"translation":translation,"coordonnees":coordonnees,
    "partielle":partielle,"gradient":gradient,"jacobienne":jacobienne,"hessienne":hessienne,
    "divergence":divergence,"rotationnel":rotationnel,"integrale_multiple":integrale_multiple,"points_critiques":points_critiques,
    "edo":edo,"edo2":edo2,"euler_num":euler_num,"rk4_num":rk4_num,"systeme_rk4":systeme_rk4,
    "laplace":laplace,"inverse_laplace":inverse_laplace,"fourier":fourier,"inverse_fourier":inverse_fourier,
    "descriptives":descriptives,"quantile":quantile,"correlation":correlation,"regression":regression,
    "normale":normal_cdf,"normale_intervalle":normal_interval,"normale_quantile":normal_quantile,
    "poisson":poisson,"binomiale_cdf":binomiale_cdf,"exponentielle":exponentielle,
    "ic_moyenne":ic_moyenne,"ic_proportion":ic_proportion,"test_student":test_student,
    "newton_num":newton_num,"dichotomie":dichotomie,"integrale_num":integrale_num,
    "inegalite":inegalite,"domaine":domaine,"domaine_fraction":domaine_fraction,"complexe":complexe,
    "racines_complexes":racines_complexes,"division_poly":division_poly,"fractions_partielles":fractions_partielles,
    "poly_racines":poly_racines,"rang":rang,"echelon":echelon,"valeurs_propres":valeurs_propres,
    "diagonalisation":diagonalisation,"serie_infinie":serie_infinie,"variations":variations,
    "resoudre_reel":resoudre_reel,"derive_fr":derive_fr,"primitive_fr":primitive_fr,
    "resoudre":resoudre_poly,"deriver_detail":deriver_detail,"primitive_detail":primitive_detail,
    "systeme_detail":systeme_detail,"verifier":verifier,"formule":formule,
    "croisement":cross_genotype,"transcription":transcription,"traduction":traduction,"mutations":mutations,
    "alleles":alleles,"selection":selection,"enzyme":enzyme,"shannon":shannon,"simpson":simpson,
    "densite_population":densite_population,"capture_recapture":capture_recapture,"datation":datation,
    "tectonique":tectonique,"gradient_geothermique":gradient_geothermique,"profondeur_echo":profondeur_echo,
    "debit_cardiaque":debit_cardiaque,"ventilation":ventilation,"potentiel_nernst":potentiel_nernst,
    "element":element,"composition":composition,"avancement_chimie":avancement_chimie,
    "concentration":concentration,"beer_lambert":beer_lambert,"conductivite":conductivite,
    "ph_acide":ph_acide,"ph_base":ph_base,"tampon":tampon,"titrage":titrage,
    "quotient":quotient,"nernst":nernst,"ordre1":ordre1,
    "convertir":convertir,"dimension":dimension,"newton":newton,"mrua":mrua,"pesanteur":pesanteur,
    "ressort":ressort,"pendule":pendule,"orbite":orbite,"resistances":resistances,"joule":joule,
    "rc":rc,"rlc":rlc,"snell":snell,"lentille":lentille,"photon":photon,"chaleur":chaleur,
    "rendement":rendement,"lorentz":lorentz,"energie_repos":energie_repos,"de_broglie":de_broglie,
    "curves":curves,"intersection":intersection,"tangente":tangente,"surface":surface,"implicite":implicite,"lancer":lancer,
    "suite_arith":suite_arith,"suite_geo":suite_geo,"stats":stats,"taylor":taylor,
    "gaz":gaz,"projectile":projectile,"radioactif":radioactif,"n_masse":n_masse,
    "avancement":avancement,"adn":adn,"logistique":logistique,
    "sin":s.sin,"cos":s.cos,"tan":s.tan,"asin":s.asin,"acos":s.acos,"atan":s.atan,
    "sqrt":s.sqrt,"exp":s.exp,"ln":s.log,"log":s.log,"abs":s.Abs,"factorial":bounded_factorial,
    "derivative":bounded_diff,"diff":bounded_diff,"integrate":integrate,"limit":s.limit,"sum":summation,
    "product":product,"factor":s.factor,"expand":s.expand,"simplify":s.simplify,
    "solve":solve,"Eq":s.Eq,"approx":bounded_approx,"matrix":s.Matrix,"det":lambda a:a.det(),
    "inverse":lambda a:a.inv(),"trinome":trinome,"binomiale":binomiale,"eqdiff":eqdiff,
    "ohm":ohm,"cinetique":cinetique,"onde":onde,"gravitation":gravitation,
    "dilution":dilution,"ph":ph,"masse":masse,"equilibre":equilibre,"incertitude":incertitude,
    "hardy":hardy,"croissance":croissance,"generation":generation,"dilution_serie":dilution_serie,
    "plot":plot
}
CONSTANTS={"pi":s.pi,"e":s.E,"I":s.I,"inf":s.oo,"c":s.Integer(299792458),
    "NA":s.Integer(602214076)*10**15,"h":s.Rational("6.62607015e-34")}
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}

# Les fonctions SymPy peuvent interpréter des chaînes via sympify.
# Autoriser uniquement les positions textuelles explicitement prévues par nos wrappers.
TEXT_ARGS={
    "corriger_exercice":{0,1,2,3,4},
    "equation_rationnelle":{0,1},"inequation_rationnelle":{0,1,2},"reaction_masses":{0},"problemes":{0},"reponse_numerique":{2,3},
    "probleme":{0},
    "constante":{0},"planete":{0,1},
    "alignement":{0,1,2},"orf":{0},"proteine":{0},"kmers":{0},
    "molecule":{0},"molecule_nom":{0},"insaturation":{0},"isomeres_formule":{0,1},
    "conique":{0},"coordonnees":{1,2},
    "inegalite":{1},
    "masse":{0},"equilibre":{0},"element":{0},"composition":{0},"avancement_chimie":{0},
    "convertir":{1,2},"dimension":{0},"resistances":{1},"adn":{0},"croisement":{0,1},
    "transcription":{0,1},"traduction":{0},"mutations":{0,1},"formule":{0,1}
}
def numeric_tree(value):
    return isinstance(value,(s.Basic,s.MatrixBase)) or (isinstance(value,(list,tuple)) and all(numeric_tree(v) for v in value))

def parse(text,bindings=None):
    # Ne pas transformer le contenu des chaînes (unités, séquences, formules).
    parts=re.split(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')""",text.strip())
    text="".join(p if i%2 else p.replace("×","*").replace("÷","/").replace("−","-").replace("^","**").replace("π","pi") for i,p in enumerate(parts))
    if not text or len(text)>500: raise ValueError("Expression vide ou trop longue (500 caractères max.).")
    tree=ast.parse(text,mode="eval")
    if sum(1 for _ in ast.walk(tree))>180: raise ValueError("Expression trop complexe.")
    def visit(node):
        if isinstance(node,ast.Constant):
            if type(node.value) in (int,float):
                literal=ast.get_source_segment(text,node).replace("_","")
                if len(literal)>100: raise ValueError("Nombre trop long.")
                exponent=re.search(r"[eE]([+-]?\d+)$",literal)
                if exponent and abs(int(exponent[1]))>1000: raise ValueError("Exposant décimal hors limites.")
                return s.Rational(literal)
            if isinstance(node.value,str): return node.value
        if isinstance(node,ast.Name):
            if node.id in CONSTANTS: return CONSTANTS[node.id]
            if bindings is not None and node.id in bindings: return bindings[node.id]
            if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]{0,20}",node.id): return s.Symbol(node.id)
        if isinstance(node,ast.UnaryOp) and type(node.op) in (ast.UAdd,ast.USub):
            value=visit(node.operand)
            if not isinstance(value,s.Expr): raise ValueError("Opérande numérique ou symbolique attendu.")
            return value if isinstance(node.op,ast.UAdd) else -value
        if isinstance(node,ast.BinOp) and type(node.op) in OPS:
            a,b=visit(node.left),visit(node.right)
            if not isinstance(a,s.Expr) or not isinstance(b,s.Expr): raise ValueError("Opérandes numériques ou symboliques attendus.")
            if isinstance(node.op,ast.Pow) and b.is_number:
                if b.is_finite is not True or b.is_real is not True or abs(b)>10000: raise ValueError("Exposant numérique hors limites.")
                if a.is_Integer and b.is_Integer and b>0 and int(abs(a)).bit_length()*int(b)>100000: raise ValueError("Résultat entier trop volumineux.")
            if isinstance(node.op,ast.Div) and b==0: raise ValueError("Division par zéro.")
            return OPS[type(node.op)](a,b)
        if isinstance(node,(ast.List,ast.Tuple)): return [visit(i) for i in node.elts]
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in FUNCTIONS and not node.keywords:
            name=node.func.id
            args=[visit(arg) for arg in node.args]
            for i,arg in enumerate(args):
                if i in TEXT_ARGS.get(name,set()):
                    if not isinstance(arg,str): raise ValueError("Argument textuel entre guillemets attendu.")
                elif not numeric_tree(arg):
                    raise ValueError("Argument numérique ou symbolique attendu ; chaîne interdite ici.")
            return FUNCTIONS[name](*args)
        raise ValueError("Syntaxe non autorisée ou fonction inconnue.")
    return visit(tree.body)

def calculate(text):
    value=parse(text)
    if isinstance(value,dict):
        if "text" in value and "steps" in value: return value
        return result(value)
    if not numeric_tree(value): raise ValueError("Résultat non numérique ou structure non autorisée.")
    return result(value)


# Interpréteur déterministe : aucune requête réseau ni évaluation de code utilisateur.
NAT_NUMBER=r"[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)(?:[eE][+-]?\d+)?"
NAT_FUNCTIONS={"sin","cos","tan","asin","acos","atan","sqrt","exp","ln","log","abs"}
NAT_CONSTANTS={"pi","e","I","inf"}
def nat_number(text):
    if not re.fullmatch(NAT_NUMBER,text.strip()): raise ValueError("Nombre décimal attendu.")
    return text.strip().replace(",",".")

def nat_math(text):
    # Remplacement limité aux expressions mathématiques, jamais aux formules chimiques.
    text=text.strip().replace("−","-").replace("×","*").replace("÷","/").replace("π","pi")
    text=re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+",lambda m:"^("+m[0].translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻","0123456789-"))+")",text)
    text=re.sub(r"(?<=\d),(?=\d)",".",text)
    text=text.replace("^","**")
    tokens=re.findall(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z][A-Za-z0-9]*|\*\*|[+\-*/()]",text)
    if "".join(tokens)!=re.sub(r"\s+","",text): raise ValueError("Expression mathématique non reconnue.")
    if not tokens: raise ValueError("Expression mathématique manquante.")
    out=[]
    for i,token in enumerate(tokens):
        if token[0].isalpha() and token not in NAT_FUNCTIONS|NAT_CONSTANTS and len(token)!=1:
            raise ValueError("Nom ambigu : "+token+". Utiliser * pour les produits de variables.")
        if token in NAT_FUNCTIONS and (i+1==len(tokens) or tokens[i+1]!="("): raise ValueError("Utiliser des parenthèses après "+token+".")
        if i:
            prev=tokens[i-1]
            end=prev==")" or prev[0].isalnum() or prev[0]=="."
            begin=token=="(" or token[0].isalnum() or token[0]=="."
            if end and begin and not(prev in NAT_FUNCTIONS and token=="("):
                if (prev[0].isdigit() or prev[0]==".") and (token[0].isdigit() or token[0]=="."): raise ValueError("Deux nombres consécutifs : opérateur manquant.")
                out.append("*")
        out.append(token)
    return "".join(out)

def nat_variable(expr,explicit=None):
    if explicit:
        if not re.fullmatch(r"[a-zA-Z]",explicit) or explicit in CONSTANTS: raise ValueError("Variable réservée ou invalide ; utiliser x ou t.")
        return explicit
    names=set(re.findall(r"(?<![A-Za-z0-9_.])[A-Za-z][A-Za-z0-9]*",expr))-NAT_FUNCTIONS-NAT_CONSTANTS
    if len(names)>1: raise ValueError("Plusieurs variables : préciser « par rapport à x ».")
    var=next(iter(names),"x")
    if var in CONSTANTS: raise ValueError("Variable réservée : "+var+". Utiliser x ou t.")
    return var

def nat_quote(text):
    return json.dumps(text,ensure_ascii=False)

def interpret_fr(text):
    if not isinstance(text,str) or not text.strip() or len(text)>500: raise ValueError("Saisir une demande de 1 à 500 caractères.")
    text=" ".join(text.strip().replace("’","'").split()).rstrip("?!")
    text=re.sub(r"\s*(?:s'il te plaît|s'il vous plaît|stp)$","",text,flags=re.I).rstrip()
    # Une ponctuation finale n'est pas nécessaire ; ne pas retirer le point d'un nombre seul.
    if text.endswith(".") and not re.fullmatch(NAT_NUMBER,text): text=text[:-1].rstrip()
    def match(pattern): return re.fullmatch(pattern,text,flags=re.I)
    m=match(r"(?:convertis|convertir|conversion de)\s+("+NAT_NUMBER+r")\s+(.+?)\s+(?:en|vers)\s+(.+)")
    if m:
        aliases={"°C":"degC","°F":"degF","celsius":"degC","fahrenheit":"degF","kelvin":"K"}
        def units(v):
            v=v.strip()
            return aliases.get(v,aliases.get(v.lower(),v))
        return f"convertir({nat_number(m[1])},{nat_quote(units(m[2]))},{nat_quote(units(m[3]))})"
    m=match(r"(?:(?:calcule|calculer|donne|trouve)\s+)?(?:la\s+)?masse molaire\s+(?:de|du|d')\s*(\S+)")
    if m: return "masse("+nat_quote(m[1])+")"
    m=match(r"(?:[ée]quilibre|[ée]quilibrer)\s+(?:la r[ée]action\s+|l'[ée]quation\s+)?(.+)")
    if m: return "equilibre("+nat_quote(m[1].replace("→","=").replace("->","="))+")"
    m=match(r"(?:(?:calcule|calculer|donne)\s+)?(?:le\s+)?croisement(?:\s+g[ée]n[ée]tique)?\s+([A-Za-z]{2,6})\s+(?:avec|et|x|×)\s+([A-Za-z]{2,6})")
    if m: return "croisement("+nat_quote(m[1])+","+nat_quote(m[2])+")"
    m=match(r"(?:traduis|traduire|traduction de)\s+(?:(?:l'|la s[ée]quence\s+)?(?:ADN|ARN)\s+)?([ACGTU]+)")
    if m: return "traduction("+nat_quote(m[1])+")"
    m=match(r"(?:transcris|transcrire|transcription de)\s+(?:l'ADN\s+|ADN\s+)?([ACGT]+)(?:\s+(codant|matrice))?")
    if m: return "transcription("+nat_quote(m[1])+","+nat_quote((m[2] or "codant").lower())+")"
    m=match(r"(?:analyse|analyser)\s+(?:l'ADN|ADN)\s+([ACGT]+)")
    if m: return "adn("+nat_quote(m[1])+")"
    m=match(r"(?:(?:calcule|calculer|trouve)\s+)?(?:l'[âa]ge|[âa]ge|datation)(?:\s+d'une roche)?\s+(?:dont il reste|avec)\s+("+NAT_NUMBER+r")\s*%\s*(?:de l'isotope initial)?\s*(?:,?\s*(?:et\s+)?(?:une\s+)?demi-vie(?:\s+de)?\s+("+NAT_NUMBER+r")\s*(?:ans?|ann[ée]es?)?)?")
    if m:
        if not m[2]: raise ValueError("Il manque la demi-vie de l'isotope. Exemple : âge avec 25 % et demi-vie de 5730 ans.")
        return f"datation(({nat_number(m[1])})/100,{nat_number(m[2])})"
    m=match(r"(?:(?:calcule|calculer|donne)\s+)?(?:le\s+)?pH\s+(?:d'un acide fort de|d'une solution d'acide fort de)\s+("+NAT_NUMBER+r")\s*mol/L")
    if m: return f"ph_acide({nat_number(m[1])})"
    m=match(r"(?:(?:calcule|calculer|trouve)\s+)?(?:la\s+)?d[ée]riv[ée]e\s+(?:de\s+)?(.+?)(?:\s+par rapport [àa]\s+([A-Za-z]))?")
    if m:
        expr=nat_math(m[1]);return f"derive_fr({expr},{nat_variable(expr,m[2])})"
    m=match(r"(?:(?:calcule|calculer|trouve)\s+)?(?:une?\s+|la\s+)?primitive\s+(?:de\s+)?(.+?)(?:\s+par rapport [àa]\s+([A-Za-z]))?")
    if m:
        expr=nat_math(m[1]);return f"primitive_fr({expr},{nat_variable(expr,m[2])})"
    m=match(r"(?:(?:calcule|calculer)\s+)?(?:l'int[ée]grale|int[ée]grale)\s+de\s+(.+?)\s+(?:entre|de)\s+(.+?)\s+(?:et|[àa])\s+(.+?)(?:\s+par rapport [àa]\s+([A-Za-z]))?")
    if m:
        expr=nat_math(m[1]);return f"integrate({expr},{nat_variable(expr,m[4])},{nat_math(m[2])},{nat_math(m[3])})"
    m=match(r"(?:r[ée]sous|r[ée]soudre)\s+(?:l'[ée]quation\s+)?(.+?)\s*=\s*(.+?)(?:\s+(?:en|pour)\s+([A-Za-z]))?")
    if m:
        lhs,rhs=nat_math(m[1]),nat_math(m[2]);return f"resoudre_reel({lhs},{rhs},{nat_variable(lhs+'+'+rhs,m[3])})"
    m=match(r"(?:trace|tracer|repr[ée]sente)\s+(?:la courbe de\s+)?(.+?)\s+(?:entre|de)\s+(.+?)\s+(?:et|[àa])\s+(.+)")
    if m:
        expr=nat_math(m[1]);return f"plot({expr},{nat_variable(expr)},{nat_math(m[2])},{nat_math(m[3])})"
    m=match(r"(?:factorise|factoriser|d[ée]veloppe|d[ée]velopper|simplifie|simplifier)\s+(.+)")
    if m:
        verb=text.split()[0].lower();command="factor" if verb.startswith("factor") else "simplify" if verb.startswith("simpl") else "expand"
        return f"{command}({nat_math(m[1])})"
    m=match(r"(?:calcule|calculer|combien font)\s+(.+)")
    if m: return nat_math(m[1])
    raise ValueError("Demande non reconnue ou incomplète. Choisir un exemple en français, préciser les données ou utiliser une commande.")

def dispatch(text,mode="auto"):
    if mode not in ("auto","commande","francais"): raise ValueError("Mode inconnu.")
    # En automatique, les phrases ont un préfixe suivi d'un espace ; les appels
    # de fonctions tels que convertir(...) gardent leur syntaxe habituelle.
    natural=mode=="francais" or (mode=="auto" and bool(re.match(r"^\s*(?:calcule|calculer|détermine|déterminer|quel|quelle|un|une|combien|donne|trouve|convertis|convertir|conversion|masse|la|le|l['’]|[âa]ge|datation|[ée]quilibre|[ée]quilibrer|croisement|traduis|traduire|traduction|transcris|transcrire|transcription|analyse|analyser|d[ée]riv[ée]e|primitive|une|int[ée]grale|r[ée]sous|r[ée]soudre|trace|tracer|repr[ée]sente|factorise|factoriser|d[ée]veloppe|d[ée]velopper|simplifie|simplifier|pH)(?:\s|['’])",text,re.I)))
    if mode=="auto" and re.match(r"^\s*l[’\'](?:int[ée]grale|[âa]ge)\s",text,re.I): natural=True
    if not natural: return calculate(text)
    if ";" in text and re.match(r"^\s*(?:calcule|calculer|trouve|détermine|déterminer)\s",text,re.I):return problemes(text) if "|" in text.split(";",1)[0] else probleme(text)
    phrase=phrase_scientifique(text)
    if phrase is not None:return phrase
    command=interpret_fr(text)
    value=calculate(command)
    value["interpreted"]=command
    return value


def calculate_json(text,mode="auto"):
    try:
        return json.dumps(dispatch(text,mode),ensure_ascii=False,allow_nan=False)
    except (ValueError,TypeError,ZeroDivisionError,SyntaxError,NotImplementedError,OverflowError,AttributeError,RecursionError,IndexError,KeyError,s.SympifyError,s.PolynomialError,s.polys.polyerrors.BasePolynomialError) as error:
        return json.dumps({"error":str(error)},ensure_ascii=False)


def notebook_cell(text,bindings):
    """Notebook: trusted internal bindings, restricted parser, no Python execution."""
    if not isinstance(text,str) or not text.strip() or len(text)>500:raise ValueError("Cellule de 1 à 500 caractères.")
    assignment=re.fullmatch(r"\s*([A-Za-z][A-Za-z0-9]{0,20})\s*:=\s*(.+)",text,re.S)
    if assignment:
        name,expression=assignment.groups()
        if name in CONSTANTS or name in FUNCTIONS:raise ValueError("Nom réservé : "+name+".")
        if name not in bindings and len(bindings)>=40:raise ValueError("40 variables maximum.")
        value=parse(expression,bindings)
        if not isinstance(value,s.Expr) or value.free_symbols or value.is_finite is not True:
            raise ValueError("Affectation : nombre scalaire fini sans variable libre attendu.")
        out=result(value,[name+" := "+str(value),"Variable disponible pour les cellules suivantes."])
        bindings[name]=value
        return out
    # Une commande symbolique peut utiliser les variables du notebook.
    # Les questions en français restent indépendantes de ces variables.
    if re.match(r"^\s*(?:calcule|calculer|trouve|détermine|déterminer|quelle?|une?|convertis|résous|trace|analyse|équilibre|traduis|transcris|factorise|développe|simplifie)\s",text,re.I):
        return dispatch(text)
    value=parse(text,bindings)
    if isinstance(value,dict) and "text" in value and "steps" in value:return value
    if not numeric_tree(value):raise ValueError("Résultat non numérique.")
    return result(value)

def notebook_json(text,bindings):
    try:
        out=notebook_cell(text,bindings)
        return json.dumps(out,ensure_ascii=False,allow_nan=False)
    except (ValueError,TypeError,ZeroDivisionError,SyntaxError,NotImplementedError,OverflowError,AttributeError,RecursionError,IndexError,KeyError,s.SympifyError,s.PolynomialError,s.polys.polyerrors.BasePolynomialError) as error:
        return json.dumps({"error":str(error)},ensure_ascii=False)


def smoke_test():
    assert calculate("1/3+1/6")["text"]=="1/2"
    assert calculate("derivative(x^3,x)")["text"]=="3*x**2"
    assert calculate('convertir(90,"km/h","m/s")')["text"]=="25"
    assert calculate('equilibre("H2+O2=H2O")')["text"]=="2 H2 + O2 → 2 H2O"
    assert dispatch("Calcule 2,5 + 1,5")["text"]=="4"
    assert "error" in json.loads(calculate_json('sqrt("2")'))
    return 6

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
    contour=calculate("implicite(x^2+y^2-1,x,y,-2,2,-2,2)")
    assert contour["graphBounds"]==[-2,2,-2,2]
    pts=[p for p in contour["curves"][0]["points"] if p[0] is not None]
    assert pts and max(abs(u*u+v*v-1) for u,v in pts)<0.02
    assert "curves" not in calculate("implicite(x^2+y^2+1,x,y,-2,2,-2,2)")
    assert calculate("implicite(x-y,x,y,-2,2,-2,2)")["curves"]
    for invalid in ["implicite(0,x,y,-2,2,-2,2)","implicite(sin(x)+y,x,y,-2,2,-2,2)","implicite(x^9+y,x,y,-2,2,-2,2)","implicite(x+y,x,x,-2,2,-2,2)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert abs(float(parse(calculate('masse("Ca(OH)2")')["text"]))-74.092)<0.001
    more = {"suite_arith(2,3,4)":"14","suite_geo(2,3,4)":"162",
        "radioactif(80,6,2)":"10","n_masse(18,18)":"1",
        "avancement([-2,-1,2],[4,1,0])":"ξmax = 1 mol ; réactifs limitants : 2",
        'adn("ACGT")':"4 bases ; GC = 50.00 %","logistique(10,100,1,0)":"10"}
    for expression, expected in more.items():
        assert calculate(expression)["text"]==expected,expression
    assert "<mfrac>" in calculate("1/3")["mathml"]
    assert "&#960;" in calculate("pi")["mathml"]
    assert "moyenne = 2" in calculate("stats([1,2,3])")["text"]
    assert float(parse(calculate("gaz(1,300,1)")["text"]))>2494
    assert abs(float(parse(calculate("projectile(10,45)")["text"]))-10.19716)<0.001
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
    chemistry = {
        'equilibre("Fe[2+]=Fe[3+]+e[-]")':"Fe[2+] → Fe[3+] + e[-]",
        'equilibre("MnO4[-]+H[+]+e[-]=Mn[2+]+H2O")':"MnO4[-] + 8 H[+] + 5 e[-] → Mn[2+] + 4 H2O",
        'equilibre("Ag[+]+Cl[-]=AgCl")':"Ag[+] + Cl[-] → AgCl",
        'concentration(1,2)':"1/2","beer_lambert(100,1,0.01)":"1",
        "conductivite([1,2],[3,4])":"11","tampon(4,1,1)":"4",
        "quotient([-1,1],[2,4])":"2","ordre1(1,1,0)":"1"
    }
    for expression,expected in chemistry.items():
        actual=calculate(expression)["text"]
        assert actual==expected,(expression,actual,expected)
    assert len(ELEMENTS)==118 and len(set(ELEMENTS))==118
    assert species("CuSO4·5H2O")==({"Cu":1,"S":1,"O":9,"H":10},0)
    assert abs(float(parse(calculate('masse("CuSO4·5H2O")')["text"]))-249.677)<0.02
    assert len(calculate('composition("H2O")')["table"]["rows"])==2
    assert calculate('avancement_chimie("H2+O2=H2O",[4,1,0])')["table"]["rows"][2][-1]=="2"
    assert abs(float(parse(calculate("ph_acide(1e-3)")["text"]))-3)<1e-6
    assert abs(float(parse(calculate("ph_base(1e-3)")["text"]))-11)<1e-6
    assert abs(float(parse(calculate("titrage(0.1,20,0.1,20)")["text"]))-7)<1e-7
    assert float(parse(calculate("titrage(0.1,20,0.1,20,4.76)")["text"]))>7
    assert abs(float(parse(calculate("nernst(1,1,1)")["text"]))-1)<1e-9
    for invalid in ['equilibre("Fe[2+]=Fe[3+]")','masse("Xx")','titrage(0.1,20,0,20)']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    biology={
        'transcription("ATGC")':"AUGC",'transcription("GCAT","matrice")':"AUGC",
        'traduction("AUGGCUUAA")':"MA*",'traduction("AAUGGCU",1)':"MA",
        'mutations("ACGT","AGGT")':"1","alleles(25,50,25)":"1/2",
        "enzyme(10,2,2)":"5","simpson([5,5])":"1/2","densite_population(100,20)":"5",
        "capture_recapture(9,9,4)":"19","datation(1/4,5730)":"11460",
        "tectonique(100,1000000)":"10","gradient_geothermique(10,70,2)":"30",
        "profondeur_echo(1500,2)":"1500","debit_cardiaque(70,70)":"49/10","ventilation(12,500)":"6"
    }
    for expression,expected in biology.items():
        actual=calculate(expression)["text"]
        assert actual==expected,(expression,actual,expected)
    assert len(CODONS)==64 and CODONS["AUG"]=="M" and CODONS["UGA"]=="*"
    mono=calculate('croisement("Aa","Aa")')
    assert mono["table"]["rows"]==[["AA","1/4","25 %"],["Aa","1/2","50 %"],["aa","1/4","25 %"]]
    assert len(calculate('croisement("AaBb","AaBb")')["table"]["rows"])==9
    assert len(calculate("enzyme(10,2,2)")["curves"][0]["points"])==201
    assert abs(float(parse(calculate("shannon([1,1])")["text"]))-0.6931471806)<1e-8
    assert abs(float(parse(calculate("selection(0.5,1,1,1,10)")["text"]))-0.5)<1e-9
    assert float(parse(calculate("potentiel_nernst(1,10,10)")["text"]))==0
    for invalid in ['croisement("Aa","Bb")','traduction("XYZ")','mutations("AC","A")','datation(2,5730)','capture_recapture(10,10,0)']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    lessons={
        "resoudre(2*x+3,7,x)":"{2}","resoudre(x^2-5*x+6,0,x)":"{2, 3}",
        "resoudre(x^2+1,0,x)":"EmptySet","deriver_detail(sin(x)*x,x)":"x*cos(x) + sin(x)",
        "primitive_detail(3*x^2,x)":"x**3","verifier(x^2-4,2,x)":"Candidat vérifié",
        "verifier(x^2-4,3,x)":"Candidat non solution",
        'formule("ohm","I",[12,6])':"2",'formule("concentration","C",[1,2])':"1/2"
    }
    for expression,expected in lessons.items():
        actual=calculate(expression)["text"]
        assert actual==expected,(expression,actual,expected)
    assert calculate("systeme_detail([[2,1],[1,-1]],[5,1])")["text"]=="Matrix([[2], [1]])"
    assert calculate("systeme_detail([[1,1],[2,2]],[1,3])")["text"]=="Aucune solution"
    assert calculate("resoudre(x,x,x)")["text"]=="Tous les réels"
    assert calculate("deriver_detail(exp(x^2),x)")["hints"]
    for invalid in ["resoudre(sin(x),0,x)","primitive_detail(sin(x),x)",'formule("ohm","I",[12,0])']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    natural_cases={
        "Calcule la dérivée de x² sin(x).":"x**2*cos(x) + 2*x*sin(x)",
        "Convertis 250 km/h en m/s.":"625/9",
        "Convertis 20 °C en K":"5863/20",
        "Calcule 2,5 + 1,5":"4",
        "Résous 2x+3=7":"{2}",
        "Calcule l'intégrale de x^2 entre 0 et 3":"9",
        "Équilibre la réaction H2 + O2 = H2O.":"2 H2 + O2 → 2 H2O",
        "Calcule la masse molaire de H2O":"18.01500000",
        "Traduis ARN AUGGCUUAA":"MA*",
        "Trouve l'âge d'une roche dont il reste 25 % de l'isotope initial, demi-vie de 5730 ans.":"11460"
    }
    for expression,expected in natural_cases.items():
        actual=dispatch(expression)["text"]
        if expression.startswith("Calcule la masse"): assert abs(float(actual)-18.015)<1e-8
        elif expression.startswith("Calcule la dérivée"): assert s.simplify(parse(actual)-parse(expected))==0
        else: assert actual==expected,(expression,actual,expected)
    assert dispatch("Calcule le croisement génétique AaBb avec AaBb")["interpreted"]=='croisement("AaBb","AaBb")'
    assert dispatch("Trace sin(x) entre -3 et 3")["points"]
    assert dispatch("convertir(90,\"km/h\",\"m/s\")")["text"]=="25"
    for invalid in ["Trouve l'âge d'une roche dont il reste 25 % de l'isotope initial","Convertis 1 kg en m","Calcule xy","Calcule la météo demain"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    for invalid in ['sqrt("2")','matrix([["2"]])','solve("x+1",x)','factor("x^2-1")','2**(2**100)','1e99999']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert calculate('convertir(1,"m^2","cm^2")')["text"]=="10000"
    assert calculate('masse("H2O")')["unit"]=="g/mol"
    for invalid in ["factorial(1000000000)","approx(pi,1000000000)","product(k,k,1,1000000000)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    advanced={
        'inegalite(x^2,"<",4,x)':"Interval.open(-2, 2)",
        "domaine(sqrt(x-1),x)":"Interval(1, oo)",
        "domaine_fraction(x-1,x-1,x)":"Union(Interval.open(-oo, 1), Interval.open(1, oo))",
        "rang([[1,2],[2,4]])":"1",
        "echelon([[1,2],[2,4]])":"Matrix([[1, 2], [0, 0]])",
        "valeurs_propres([[2,0],[0,3]])":"{2, 3}",
        "division_poly(x^2-1,x-1,x)":"x + 1",
        "racines_complexes(0,3)":"{0}",
        "serie_infinie(1/2^k,k,1)":"1",
        "serie_infinie(1/k,k,1)":"Divergente"
    }
    for expression,expected in advanced.items():
        actual=calculate(expression)["text"]
        assert actual==expected,(expression,actual,expected)
    assert calculate("complexe(3+4*I)")["table"]["rows"][2]==["Module","5"]
    assert calculate("poly_racines((x-1)^2*(x+2),x)")["table"]["rows"][1][1]=="2"
    assert s.simplify(parse(calculate("fractions_partielles(1/(x*(x+1)),x)")["text"])-1/(s.Symbol("x")*(s.Symbol("x")+1)))==0
    assert calculate("diagonalisation([[1,1],[0,1]])")["text"]=="Non diagonalisable sur les complexes"
    assert [r[2] for r in calculate("variations(x^2,1,x)")["table"]["rows"]]==["Décroissante","Croissante"]
    assert len(calculate("variations(x-1,x-1,x)")["table"]["rows"])==2
    for invalid in ['inegalite(x,"=",1,x)',"domaine_fraction(x,0,x)","rang([[1,2],[3]])","racines_complexes(1,0)","variations(sin(x),1,x)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    numerical={
        "quantile([1,2,3,4],1/4)":"7/4",
        "correlation([1,2,3],[2,4,6])":"1",
        "regression([1,2,3],[2,4,6])":"2*x",
        "regression([-1,0,1],[1,0,1],2)":"x**2",
        "binomiale_cdf(2,1/2,1)":"3/4"
    }
    for expression,expected in numerical.items():
        assert calculate(expression)["text"]==expected,expression
    approximate={
        "normale(0)":.5,"normale_intervalle(-1,1)":.682689492137,
        "normale_quantile(0.5)":0,"poisson(1,0)":.367879441171,
        "exponentielle(1,1)":.632120558829,"newton_num(x^2-2,x,1)":2**.5,
        "dichotomie(x^2-2,x,1,2)":2**.5,"integrale_num(x^2,x,0,1)":1/3,
        "test_student([1,2,3],2)":1
    }
    for expression,expected in approximate.items():
        assert abs(float(parse(calculate(expression)["text"]))-expected)<1e-8,expression
    assert len(calculate("descriptives([1,2,3])")["table"]["rows"])==11
    ci=ic_moyenne([s.Integer(1),s.Integer(2),s.Integer(3)])
    assert abs(float(student_quantile(.975,2))-4.30265272975)<1e-7
    assert "Interval" in ci["text"]
    assert "Interval" in calculate("ic_proportion(0,10)")["text"]
    assert len(calculate("regression([1,2,3],[2,4,6])")["scatter"])==3
    for invalid in ["correlation([1,1],[2,3])","regression([1,1],[2,3])","normale_quantile(1)","ic_moyenne([1,1])","dichotomie(1/x,x,-1,1)","integrale_num(1/x,x,-1,1)","newton_num(x^2+1,x,0)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    multi={
        "partielle(x^2*y,x)":"2*x*y",
        "gradient(x^2+y^2,[x,y])":"Matrix([[2*x], [2*y]])",
        "jacobienne([x*y,x+y],[x,y])":"Matrix([[y, x], [1, 1]])",
        "hessienne(x^2+y^2,[x,y])":"Matrix([[2, 0], [0, 2]])",
        "divergence([x,y,z],[x,y,z])":"3",
        "rotationnel([-y,x,0],[x,y,z])":"Matrix([[0], [0], [2]])",
        "integrale_multiple(x+y,[x,y],[[0,1],[0,1]])":"1",
        "integrale_multiple(1,[x,y,z],[[0,1],[0,2],[0,3]])":"6",
        "integrale_multiple(1,[x,y],[[0,y],[0,1]])":"1/2",
        "laplace(1,t,p)":"1/p"
    }
    for expression,expected in multi.items():
        assert calculate(expression)["text"]==expected,expression
    assert calculate("points_critiques(x^2+y^2,[x,y])")["table"]["rows"][0][-1]=="Minimum local strict"
    assert calculate("points_critiques(x^2-y^2,[x,y])")["table"]["rows"][0][-1]=="Point selle"
    t=s.Symbol("t");y=s.Symbol("y")
    assert s.simplify(s.dsolve(s.Eq(s.diff(s.Function("Y")(t),t),s.Function("Y")(t)),ics={s.Function("Y")(0):1}).rhs-s.exp(t))==0
    assert calculate("edo(y,t,y,0,1)")["text"]=="Eq(Y(t), exp(t))"
    assert "cos(t)" in calculate("edo2(0,1,0,t,0,1,0)")["text"]
    assert abs(float(parse(calculate("euler_num(y,t,y,0,1,1,10)")["text"]))-1.1**10)<1e-10
    assert abs(float(parse(calculate("rk4_num(y,t,y,0,1,1,100)")["text"]))-float(s.E))<1e-8
    assert abs(calculate("systeme_rk4([v,-y],t,[y,v],0,[1,0],1,100)")["curves"][0]["points"][-1][1]-float(s.cos(1)))<1e-8
    assert "Heaviside" in calculate("inverse_laplace(1/p,p,t)")["text"]
    assert calculate("fourier(exp(-pi*x^2),x,k)")["text"]=="exp(-pi*k**2)"
    assert calculate("inverse_fourier(exp(-pi*k^2),k,x)")["text"]=="exp(-pi*x**2)"
    for invalid in ["gradient(x+y,[x,x])","divergence([x],[x,y])","integrale_multiple(1,[x,y],[[0,x],[0,1]])","rk4_num(y,t,y,0,1,1,0)","systeme_rk4([v,-y],t,[y,v],0,[1],1,100)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    geometry={
        "produit_scalaire([1,2],[3,4])":"11",
        "produit_vectoriel([1,0,0],[0,1,0])":"Matrix([[0], [0], [1]])",
        "produit_mixte([1,0,0],[0,1,0],[0,0,1])":"1",
        "distance_points([0,0],[3,4])":"5",
        "angle_vecteurs([1,0],[0,1])":"pi/2",
        "projection([2,3],[1,0])":"Matrix([[2], [0]])",
        "droite_intersection([0,0],[1,1],[0,2],[1,-1])":"Matrix([[1], [1]])",
        "droite_intersection([0,0],[1,0],[0,1],[1,0])":"Aucune intersection",
        "droite_intersection([0,0],[1,0],[2,0],[1,0])":"Droites confondues",
        "plan_droite([0,0,0],[0,0,1],[0,0,2],[0,0,1])":"Matrix([[0], [0], [2]])",
        "distance_plan([0,0,3],[0,0,1],[0,0,1])":"2",
        "distance_droite([0,3],[0,0],[1,0])":"3",
        "rotation2d([1,0],pi/2)":"Matrix([[0], [1]])",
        "translation([1,2],[3,4])":"Matrix([[4], [6]])",
        'coordonnees([1,pi/2],"polaire","cartesien")':"Matrix([[0], [1]])",
        'coordonnees([0,0,2],"cartesien","spherique")':"Matrix([[2], [0], [0]])"
    }
    for expression,expected in geometry.items():
        assert calculate(expression)["text"]==expected,expression
    assert calculate("plans_intersection([1,0,0],[1,0,0],[0,2,0],[0,1,0])")["text"]=="Matrix([[1], [2], [0]])"
    assert len(calculate("cercle([0,0],2)")["curves"][0]["points"])==241
    assert calculate("sphere([0,0,0],2)")["text"]=="Eq(x**2 + y**2 + z**2, 4)"
    assert len(calculate('conique("hyperbole",[0,0],2,1)')["curves"])==2
    for invalid in ["angle_vecteurs([0,0],[1,0])","produit_vectoriel([1,2],[3,4])","projection([1,2],[0,0])","cercle([0,0],0)",'coordonnees([1,2],"cartesien","spherique")']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    advanced_physics={
        "impedance_rlc(10,0,0,50)":"10",
        "circuit_noeuds(3,[[1,2,100],[2,0,100]],[[1,0,10]],[])":"Matrix([[0], [10], [5]])",
        "circuit_noeuds(2,[[1,0,10]],[],[[0,1,2]])":"Matrix([[0], [20]])",
        "circuit_noeuds(2,[[1,0,2*I]],[[1,0,10]],[])":"Matrix([[0], [10]])",
        "puissance_ac(10,20)":"40",
        "force_lorentz(2,[1,0,0],[0,0,0],[0,0,3])":"Matrix([[0], [-6], [0]])",
        "induction(10,0,2,1)":"-20",
        "hydrostatique(1000,10,2)":"20000",
        "archimede(1000,1/10,10)":"1000",
        "bernoulli(100000,1000,0,0,2,0)":"98000",
        "reynolds(1000,1,1/100,1/1000)":"10000",
        "carnot(600,300)":"1/2",
        "travail_isotherme(1,300,1,1)":"0",
        "energie_relativiste(1,0)":"0",
        "propagation(x+y,[x,y],[1,2],[3,4])":"5"
    }
    for expression,expected in advanced_physics.items():
        assert calculate(expression)["text"]==expected,expression
    assert calculate("circuit_noeuds(2,[[1,0,10]],[[1,0,10]],[])")["table"]["rows"][1][3]=="-1"
    assert calculate("puissance_ac(2*I,10)")["text"]=="50*I"
    assert s.simplify(parse(calculate("poiseuille(8,1,1,1)")["text"])-s.pi)==0
    assert abs(float(parse(calculate("champ_electrique(1,1)")["text"]))-8.9875517923e9)<1e-3
    assert float(parse(calculate("puits_quantique(1,1,1)")["text"]))>0
    assert calculate("coulomb(1,-1,1)")["text"]=="-89875517923/10"
    assert s.simplify(parse(calculate("vis_viva(100000000000,1,1)")["text"])-s.sqrt(s.Rational("6.67430")))==0
    for invalid in ["circuit_noeuds(3,[[1,0,10]],[[1,0,10]],[])","circuit_noeuds(2,[],[[1,0,1],[1,0,2]],[])","circuit_noeuds(2,[[1,0,0]],[],[])","carnot(300,600)","energie_relativiste(1,c)","propagation(1/x,[x],[0],[1])"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    organic={
        'molecule("CCO")':"C2H6O",'molecule("CC(=O)O")':"C2H4O2",
        'molecule("C1CCCCC1")':"C6H12",'molecule("C#C")':"C2H2",
        'molecule("CC(=O)OCC")':"C4H8O2",'molecule_nom("éthanol")':"C2H6O",
        'insaturation("C6H6")':"4",'isomeres_formule("CCO","COC")':"Même formule : C2H6O",
        "gibbs(10000,20,300)":"4000","constante_equilibre(0,300)":"1",
        "van_t_hoff(2,1000,300,300)":"2","arrhenius(10,0,300)":"10",
        "cinetique_ordre(1,1,1,2)":"1/2","cinetique_ordre(1,2,1,0)":"0"
    }
    for expression,expected in organic.items():
        assert calculate(expression)["text"]==expected,expression
    assert calculate('molecule("CC(O)=O")')["text"]=="C2H4O2"
    assert "Alcool" in calculate('molecule("CCO")')["table"]["rows"][6][1]
    assert "Ester" in calculate('molecule("CC(=O)OCC")')["table"]["rows"][6][1]
    assert len(calculate('molecule("C1CCCCC1")')["molecule"]["bonds"])==6
    assert abs(float(parse(calculate("solubilite(1e-10,[1,1])")["text"]))-1e-5)<1e-14
    assert abs(float(parse(calculate("solubilite_ion_commun(1e-10,[1,1],[0.1,0])")["text"]))-1e-9)<1e-15
    for invalid in ['molecule("c1ccccc1")','molecule("C(C)(C)(C)(C)C")','molecule("C1CC")','molecule("[NH4+]")','molecule("C()")','insaturation("CH8")',"solubilite(0,[1,1])","gibbs(1,1,0)","cinetique_ordre(1,1,1,3)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    bioadvanced={
        'alignement("ACGT","ACGT")':"8",'alignement("ACGT","AGT")':"4",
        'alignement("TTACGT","ACGTAA","local")':"8",'orf("ATGAAATAA")':"1",
        'orf("TTATTTCAT")':"1",'kmers("AAAA",2)':"1",
        "datation_fille(1,3,5730)":"11460","distance_sismique(6,3,10)":"60","flux_geothermique(3,25)":"75"
    }
    for expression,expected in bioadvanced.items():
        assert calculate(expression)["text"]==expected,expression
    assert calculate('orf("ATGAAATAA")')["table"]["rows"][0]==["+1","1","9","2","MK"]
    assert abs(float(parse(calculate('proteine("GG")')["text"]))-132.119)<1e-8
    assert abs(float(parse(calculate("climat_equilibre(1361,0.3)")["text"]))-254.578)<0.02
    assert abs(float(parse(calculate("energie_sismique(6)")["text"]))-10**13.8)/10**13.8<1e-8
    for expression in ["sir([990,10,0],0.3,0.1,100,300)","seir([990,0,10,0],0.3,0.2,0.1,100,300)"]:
        curves0=calculate(expression)["curves"]
        assert abs(sum(c["points"][-1][1] for c in curves0)-1000)<1e-5
        assert all(v>=-1e-7 for c in curves0 for _,v in c["points"])
    assert len(calculate("lotka_volterra([40,9],0.6,0.025,0.0125,0.4,10,100)")["curves"])==2
    for invalid in ['alignement("AT","AU")','orf("AXT")','proteine("AX")','kmers("A",2)',"sir([1,0,0],100,1,10,1)","distance_sismique(3,6,1)","datation_fille(0,1,1)","climat_equilibre(1361,2)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert calculate('constante("c")')["text"]=="299792458"
    assert calculate('constante("h")')["unit"]=="J·s"
    assert calculate('planete("Venus","diametre")')["text"]=="12104"
    assert calculate('planete("Terre","periode")')["text"]=="1826/5"
    assert len(calculate('planete("Mars")')["table"]["rows"])==6
    for invalid in ['constante("inconnue")','planete("Pluton")','planete("Mars","inconnu")']:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    problems={
        "Calcule la vitesse en km/h ; distance = 150 km ; durée = 2 h":"75",
        "Calcule la force ; masse = 500 g ; acceleration = 4 m/s^2":"2",
        "Calcule l'intensité ; tension = 12 V ; resistance = 2 kohm":"3/500",
        "Calcule l'énergie électrique ; tension = 12 V ; resistance = 6 ohm ; durée = 2 min":"2880",
        "Calcule l'énergie cinétique ; masse = 2 kg ; distance = 100 m ; durée = 10 s":"100",
        "Calcule la concentration ; masse solute = 18 g ; masse molaire = 18 g/mol ; volume = 500 mL":"2",
        "Calcule le poids ; masse = 10 kg ; sur Mars":"37",
        "Calcule la chaleur ; masse = 2 kg ; capacite thermique massique = 4200 J/(kg*K) ; variation de temperature = 10 K":"84000",
        "Calcule la longueur d'onde ; vitesse = 340 m/s ; frequence = 170 Hz":"2"
    }
    for expression,expected in problems.items():
        assert dispatch(expression)["text"]==expected,expression
    assert len(dispatch("Calcule la force ; masse = 500 g ; acceleration = 4 m/s^2")["table"]["rows"])==2
    for invalid in ["Calcule la force ; masse = 2 kg","Calcule la vitesse ; distance = 2 kg ; durée = 1 s","Calcule la puissance ; tension = 10 V ; intensite = 1 A ; resistance = 2 ohm","Calcule la force ; masse = 1 kg ; masse = 2 kg ; acceleration = 1 m/s^2","Calcule la vitesse en kg ; distance = 1 m ; durée = 1 s","Calcule la vitesse ; distance = 1 m ; durée = 0 s"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert dispatch("Un objet de 2 kg se déplace à 36 km/h. Quelle est son énergie cinétique ?")["text"]=="100"
    assert dispatch("Une voiture parcourt 150 km en 2 h. Quelle est sa vitesse moyenne en km/h ?")["text"]=="75"
    assert dispatch("Une résistance de 2 kohm est soumise à une tension de 12 V. Quelle est l'intensité en mA ?")["text"]=="6"
    assert dispatch("Quel est le poids d'un objet de 10 kg sur Mars ?")["text"]=="37"
    assert dispatch("Quelle est la gravité sur Mars ?")["text"]=="37/10"
    assert "error" in json.loads(calculate_json("Une voiture parcourt 150 kg en 2 h. Quelle est sa vitesse moyenne ?"))
    bindings={}
    assert notebook_cell("a := 1/3",bindings)["text"]=="1/3"
    assert notebook_cell("a*3",bindings)["text"]=="1"
    assert notebook_cell("a := a+1",bindings)["text"]=="4/3"
    assert notebook_cell("a",{})["text"]=="a"
    assert "error" in json.loads(notebook_json("pi := 1",bindings))
    assert "error" in json.loads(notebook_json("b := x+1",bindings))
    assert "error" in json.loads(notebook_json("a := 1/0",bindings))
    assert bindings["a"]==s.Rational(4,3)
    assert "error" in json.loads(notebook_json("__import__('os')",bindings))
    assert notebook_cell("derivative(a*x^2,x)",bindings)["text"]=="8*x/3"
    assert "error" in json.loads(calculate_json("derivative(x,x,1000000000)"))
    assert calculate("derivative(x^4,x,2)")["text"]=="12*x**2"
    assert calculate("derivative(x+y^12,x,0,y,12)")["text"]=="479001600"
    assert calculate("derivative(x^4,x,0)")["text"]=="x**4"
    assert calculate("derivative(x^2*y^3,x,2,y,3)")["text"]=="12"
    for invalid in ["derivative(x,x,12,x)", "derivative(x,2)", "derivative(x,x,1,1)", "derivative(x,x,-1)"]:
        assert "error" in json.loads(calculate_json(invalid)),invalid
    assert abs(float(parse(calculate('masse("H2O")')["text"]))-18.015)<0.00001
    assert "error" in json.loads(calculate_json('masse("Tc")'))
    smoke_test()
    return len(cases)+6+len(more)+10+len(physics)+4+len(chemistry)+13+len(biology)+12+len(lessons)+7+len(natural_cases)+7+8+6+3+len(advanced)+11+len(numerical)+len(approximate)+12+len(multi)+16+len(geometry)+9+len(advanced_physics)+13+len(organic)+15+len(bioadvanced)+17+8+len(problems)+13+10+4

if __name__=="__main__":
    print(f"{selftest()} vérifications réussies.")
