"use strict";
const KnowledgeData={
  "sources": {
    "si": [
      "BIPM — constantes du SI",
      "https://www.bipm.org/fr/measurement-units/si-defining-constants"
    ],
    "nist": [
      "NIST — CODATA 2022",
      "https://physics.nist.gov/cuu/Constants/"
    ],
    "nasa": [
      "NASA — Planetary Fact Sheet",
      "https://nssdc.gsfc.nasa.gov/planetary/factsheet/index.html"
    ],
    "ciaaw": [
      "CIAAW — masses atomiques 2024",
      "https://ciaaw.org/abridged-atomic-weights.htm"
    ],
    "physics": [
      "OpenStax — University Physics",
      "https://openstax.org/books/university-physics-volume-1/pages/preface"
    ],
    "chemistry": [
      "OpenStax — Chemistry 2e",
      "https://openstax.org/books/chemistry-2e/pages/1-introduction"
    ],
    "biology": [
      "OpenStax — Biology 2e",
      "https://openstax.org/books/biology-2e/pages/1-introduction"
    ],
    "math": [
      "OpenStax — Calculus 1",
      "https://openstax.org/books/calculus-volume-1/pages/1-introduction"
    ],
    "pubchem": [
      "NIH — PubChem",
      "https://pubchem.ncbi.nlm.nih.gov/"
    ],
    "electricity": [
      "OpenStax — University Physics 2",
      "https://openstax.org/books/university-physics-volume-2/pages/1-introduction"
    ]
  },
  "constants": [
    [
      "c",
      "Vitesse de la lumière",
      "299792458",
      "m/s",
      "Exacte",
      "si"
    ],
    [
      "h",
      "Constante de Planck",
      "6.62607015e-34",
      "J·s",
      "Exacte",
      "si"
    ],
    [
      "q_e",
      "Charge élémentaire",
      "1.602176634e-19",
      "C",
      "Exacte",
      "si"
    ],
    [
      "k_B",
      "Constante de Boltzmann",
      "1.380649e-23",
      "J/K",
      "Exacte",
      "si"
    ],
    [
      "NA",
      "Constante d’Avogadro",
      "6.02214076e23",
      "mol⁻¹",
      "Exacte",
      "si"
    ],
    [
      "nu_Cs",
      "Fréquence hyperfine du césium 133",
      "9192631770",
      "Hz",
      "Exacte",
      "si"
    ],
    [
      "K_cd",
      "Efficacité lumineuse à 540 THz",
      "683",
      "lm/W",
      "Exacte",
      "si"
    ],
    [
      "R",
      "Constante molaire des gaz",
      "8.31446261815324",
      "J/(mol·K)",
      "Exacte",
      "nist"
    ],
    [
      "G",
      "Constante gravitationnelle",
      "6.67430e-11",
      "m³/(kg·s²)",
      "Mesurée",
      "nist"
    ],
    [
      "m_e",
      "Masse de l’électron",
      "9.1093837139e-31",
      "kg",
      "Mesurée",
      "nist"
    ],
    [
      "g0",
      "Pesanteur normale",
      "9.80665",
      "m/s²",
      "Convention",
      "nist"
    ],
    [
      "sigma_SB",
      "Constante de Stefan-Boltzmann",
      "5.670374419e-8",
      "W/(m²·K⁴)",
      "Arrondie",
      "nist"
    ],
    [
      "hbar",
      "Constante de Planck réduite",
      "1.054571817e-34",
      "J·s",
      "Arrondie",
      "nist"
    ]
  ],
  "planets": [
    [
      "Mercure",
      "0.330",
      4879,
      5429,
      "3.7",
      "88.0",
      "57.9"
    ],
    [
      "Vénus",
      "4.87",
      12104,
      5243,
      "8.9",
      "224.7",
      "108.2"
    ],
    [
      "Terre",
      "5.97",
      12756,
      5514,
      "9.8",
      "365.2",
      "149.6"
    ],
    [
      "Mars",
      "0.642",
      6792,
      3934,
      "3.7",
      "687",
      "228"
    ],
    [
      "Jupiter",
      "1898",
      142984,
      1326,
      "23.1",
      "4331",
      "778.5"
    ],
    [
      "Saturne",
      "568",
      120536,
      687,
      "9.0",
      "10747",
      "1432"
    ],
    [
      "Uranus",
      "86.8",
      51118,
      1270,
      "8.7",
      "30589",
      "2867"
    ],
    [
      "Neptune",
      "102",
      49528,
      1638,
      "11.0",
      "59800",
      "4515"
    ]
  ],
  "elements": [
    "H",
    "He",
    "Li",
    "Be",
    "B",
    "C",
    "N",
    "O",
    "F",
    "Ne",
    "Na",
    "Mg",
    "Al",
    "Si",
    "P",
    "S",
    "Cl",
    "Ar",
    "K",
    "Ca",
    "Sc",
    "Ti",
    "V",
    "Cr",
    "Mn",
    "Fe",
    "Co",
    "Ni",
    "Cu",
    "Zn",
    "Ga",
    "Ge",
    "As",
    "Se",
    "Br",
    "Kr",
    "Rb",
    "Sr",
    "Y",
    "Zr",
    "Nb",
    "Mo",
    "Tc",
    "Ru",
    "Rh",
    "Pd",
    "Ag",
    "Cd",
    "In",
    "Sn",
    "Sb",
    "Te",
    "I",
    "Xe",
    "Cs",
    "Ba",
    "La",
    "Ce",
    "Pr",
    "Nd",
    "Pm",
    "Sm",
    "Eu",
    "Gd",
    "Tb",
    "Dy",
    "Ho",
    "Er",
    "Tm",
    "Yb",
    "Lu",
    "Hf",
    "Ta",
    "W",
    "Re",
    "Os",
    "Ir",
    "Pt",
    "Au",
    "Hg",
    "Tl",
    "Pb",
    "Bi",
    "Po",
    "At",
    "Rn",
    "Fr",
    "Ra",
    "Ac",
    "Th",
    "Pa",
    "U",
    "Np",
    "Pu",
    "Am",
    "Cm",
    "Bk",
    "Cf",
    "Es",
    "Fm",
    "Md",
    "No",
    "Lr",
    "Rf",
    "Db",
    "Sg",
    "Bh",
    "Hs",
    "Mt",
    "Ds",
    "Rg",
    "Cn",
    "Nh",
    "Fl",
    "Mc",
    "Lv",
    "Ts",
    "Og"
  ],
  "elementNames": {
    "H": "Hydrogène",
    "He": "Hélium",
    "Li": "Lithium",
    "Be": "Béryllium",
    "B": "Bore",
    "C": "Carbone",
    "N": "Azote",
    "O": "Oxygène",
    "F": "Fluor",
    "Ne": "Néon",
    "Na": "Sodium",
    "Mg": "Magnésium",
    "Al": "Aluminium",
    "Si": "Silicium",
    "P": "Phosphore",
    "S": "Soufre",
    "Cl": "Chlore",
    "Ar": "Argon",
    "K": "Potassium",
    "Ca": "Calcium",
    "Fe": "Fer",
    "Cu": "Cuivre",
    "Zn": "Zinc",
    "Ag": "Argent",
    "Au": "Or",
    "Hg": "Mercure",
    "Pb": "Plomb",
    "U": "Uranium",
    "Sc": "Scandium",
    "Ti": "Titane",
    "V": "Vanadium",
    "Cr": "Chrome",
    "Mn": "Manganèse",
    "Co": "Cobalt",
    "Ni": "Nickel",
    "Ga": "Gallium",
    "Ge": "Germanium",
    "As": "Arsenic",
    "Se": "Sélénium",
    "Br": "Brome",
    "Kr": "Krypton",
    "Rb": "Rubidium",
    "Sr": "Strontium",
    "Y": "Yttrium",
    "Zr": "Zirconium",
    "Nb": "Niobium",
    "Mo": "Molybdène",
    "Tc": "Technétium",
    "Ru": "Ruthénium",
    "Rh": "Rhodium",
    "Pd": "Palladium",
    "Cd": "Cadmium",
    "In": "Indium",
    "Sn": "Étain",
    "Sb": "Antimoine",
    "Te": "Tellure",
    "I": "Iode",
    "Xe": "Xénon",
    "Cs": "Césium",
    "Ba": "Baryum",
    "La": "Lanthane",
    "Ce": "Cérium",
    "Pr": "Praséodyme",
    "Nd": "Néodyme",
    "Pm": "Prométhium",
    "Sm": "Samarium",
    "Eu": "Europium",
    "Gd": "Gadolinium",
    "Tb": "Terbium",
    "Dy": "Dysprosium",
    "Ho": "Holmium",
    "Er": "Erbium",
    "Tm": "Thulium",
    "Yb": "Ytterbium",
    "Lu": "Lutécium",
    "Hf": "Hafnium",
    "Ta": "Tantale",
    "W": "Tungstène",
    "Re": "Rhénium",
    "Os": "Osmium",
    "Ir": "Iridium",
    "Pt": "Platine",
    "Tl": "Thallium",
    "Bi": "Bismuth",
    "Po": "Polonium",
    "At": "Astate",
    "Rn": "Radon",
    "Fr": "Francium",
    "Ra": "Radium",
    "Ac": "Actinium",
    "Th": "Thorium",
    "Pa": "Protactinium",
    "Np": "Neptunium",
    "Pu": "Plutonium",
    "Am": "Américium",
    "Cm": "Curium",
    "Bk": "Berkélium",
    "Cf": "Californium",
    "Es": "Einsteinium",
    "Fm": "Fermium",
    "Md": "Mendélévium",
    "No": "Nobélium",
    "Lr": "Lawrencium",
    "Rf": "Rutherfordium",
    "Db": "Dubnium",
    "Sg": "Seaborgium",
    "Bh": "Bohrium",
    "Hs": "Hassium",
    "Mt": "Meitnérium",
    "Ds": "Darmstadtium",
    "Rg": "Roentgenium",
    "Cn": "Copernicium",
    "Nh": "Nihonium",
    "Fl": "Flérovium",
    "Mc": "Moscovium",
    "Lv": "Livermorium",
    "Ts": "Tennesse",
    "Og": "Oganesson"
  },
  "elementWeights": {
    "H": "1.0080",
    "He": "4.0026",
    "Li": "6.94",
    "Be": "9.0122",
    "B": "10.81",
    "C": "12.011",
    "N": "14.007",
    "O": "15.999",
    "F": "18.998",
    "Ne": "20.180",
    "Na": "22.990",
    "Mg": "24.305",
    "Al": "26.982",
    "Si": "28.085",
    "P": "30.974",
    "S": "32.06",
    "Cl": "35.45",
    "Ar": "39.95",
    "K": "39.098",
    "Ca": "40.078",
    "Sc": "44.956",
    "Ti": "47.867",
    "V": "50.942",
    "Cr": "51.996",
    "Mn": "54.938",
    "Fe": "55.845",
    "Co": "58.933",
    "Ni": "58.693",
    "Cu": "63.546",
    "Zn": "65.38",
    "Ga": "69.723",
    "Ge": "72.630",
    "As": "74.922",
    "Se": "78.971",
    "Br": "79.904",
    "Kr": "83.798",
    "Rb": "85.468",
    "Sr": "87.62",
    "Y": "88.906",
    "Zr": "91.222",
    "Nb": "92.906",
    "Mo": "95.95",
    "Ru": "101.07",
    "Rh": "102.91",
    "Pd": "106.42",
    "Ag": "107.87",
    "Cd": "112.41",
    "In": "114.82",
    "Sn": "118.71",
    "Sb": "121.76",
    "Te": "127.60",
    "I": "126.90",
    "Xe": "131.29",
    "Cs": "132.91",
    "Ba": "137.33",
    "La": "138.91",
    "Ce": "140.12",
    "Pr": "140.91",
    "Nd": "144.24",
    "Sm": "150.36",
    "Eu": "151.96",
    "Gd": "157.25",
    "Tb": "158.93",
    "Dy": "162.50",
    "Ho": "164.93",
    "Er": "167.26",
    "Tm": "168.93",
    "Yb": "173.05",
    "Lu": "174.97",
    "Hf": "178.49",
    "Ta": "180.95",
    "W": "183.84",
    "Re": "186.21",
    "Os": "190.23",
    "Ir": "192.22",
    "Pt": "195.08",
    "Au": "196.97",
    "Hg": "200.59",
    "Tl": "204.38",
    "Pb": "207.2",
    "Bi": "208.98",
    "Th": "232.04",
    "Pa": "231.04",
    "U": "238.03"
  },
  "formulas": [
    [
      "Mathématiques",
      "Discriminant",
      "Δ = b² − 4ac",
      "a ≠ 0, équation du second degré",
      "trinome(1,-5,6)",
      "math"
    ],
    [
      "Mathématiques",
      "Dérivée d’un produit",
      "(uv)′ = u′v + uv′",
      "Fonctions dérivables",
      "deriver_detail(x*sin(x),x)",
      "math"
    ],
    [
      "Mathématiques",
      "Théorème fondamental de l’analyse",
      "∫ₐᵇ f(x) dx = F(b) − F(a)",
      "f continue et F primitive",
      "integrate(x^2,x,0,3)",
      "math"
    ],
    [
      "Mathématiques",
      "Série géométrique",
      "Σ qⁿ = 1/(1−q)",
      "n ≥ 0, |q| < 1",
      "serie_infinie(1/2^k,k,0)",
      "math"
    ],
    [
      "Mathématiques",
      "Produit scalaire",
      "u·v = Σ uᵢvᵢ",
      "Coordonnées orthonormées",
      "produit_scalaire([1,2],[3,4])",
      "math"
    ],
    [
      "Physique",
      "Deuxième loi de Newton",
      "Σ F = ma",
      "Masse constante, référentiel inertiel",
      "newton(2,3)",
      "physics"
    ],
    [
      "Physique",
      "Énergie cinétique",
      "Ec = mv²/2",
      "Régime non relativiste",
      "cinetique(2,3)",
      "physics"
    ],
    [
      "Physique",
      "Gravitation universelle",
      "F = Gm₁m₂/r²",
      "Masses ponctuelles ou symétrie sphérique",
      "gravitation(2,3,1)",
      "physics"
    ],
    [
      "Physique",
      "Poussée d’Archimède",
      "F = ρVg",
      "Fluide au repos, volume déplacé",
      "archimede(1000,0.01)",
      "physics"
    ],
    [
      "Physique",
      "Nombre de Reynolds",
      "Re = ρvL/μ",
      "Longueur caractéristique et viscosité dynamique",
      "reynolds(1000,1,0.01,0.001)",
      "physics"
    ],
    [
      "Physique",
      "Énergie potentielle élastique",
      "E = kx²/2",
      "Ressort idéal, énergie potentielle",
      "ressort(100,0.2)",
      "physics"
    ],
    [
      "Physique",
      "Pendule simple",
      "T = 2π√(L/g)",
      "Petites oscillations, frottements négligés",
      "pendule(1,9.81)",
      "physics"
    ],
    [
      "Chimie",
      "Quantité de matière",
      "n = m/M",
      "Masse et masse molaire cohérentes",
      "n_masse(18,18)",
      "chemistry"
    ],
    [
      "Chimie",
      "Concentration molaire",
      "C = n/V",
      "Volume en litres",
      "concentration(0.1,0.5)",
      "chemistry"
    ],
    [
      "Chimie",
      "Dilution",
      "C₁V₁ = C₂V₂",
      "Conservation de la quantité de soluté",
      "dilution(0.2,10,100)",
      "chemistry"
    ],
    [
      "Chimie",
      "Gaz parfait",
      "pV = nRT",
      "T en kelvins, volume en m³",
      "gaz(1,300,1)",
      "chemistry"
    ],
    [
      "Chimie",
      "Énergie libre de Gibbs",
      "ΔG = ΔH − TΔS",
      "ΔH en J/mol, ΔS en J/(mol·K)",
      "gibbs(10000,20,300)",
      "chemistry"
    ],
    [
      "Chimie",
      "Constante d’équilibre",
      "ΔG° = −RT ln K",
      "Activités relatives aux états standard",
      "constante_equilibre(-5000,298.15)",
      "chemistry"
    ],
    [
      "Chimie",
      "Loi d’Arrhenius",
      "k = A exp(−Ea/RT)",
      "Ea en J/mol, T en kelvins",
      "arrhenius(1e6,50000,298.15)",
      "chemistry"
    ],
    [
      "SVT",
      "Hardy-Weinberg",
      "p² + 2pq + q² = 1",
      "Population idéale, deux allèles, p+q=1",
      "hardy(0.7)",
      "biology"
    ],
    [
      "SVT",
      "Michaelis-Menten",
      "v = Vmax[S]/(Km+[S])",
      "Vitesse initiale, modèle simple",
      "enzyme(10,2,2)",
      "biology"
    ],
    [
      "SVT",
      "Croissance exponentielle",
      "N(t) = N₀ exp(rt)",
      "Ressources non limitantes",
      "croissance(100,0.2,5)",
      "biology"
    ],
    [
      "SVT",
      "Croissance logistique",
      "N(t) = K/(1+(K/N₀−1)exp(−rt))",
      "Capacité limite et taux constants",
      "logistique(10,100,1,4)",
      "biology"
    ],
    [
      "SVT",
      "Datation radioactive",
      "t = −t½ ln(f)/ln 2",
      "Système fermé, fraction restante f",
      "datation(1/4,5730)",
      "chemistry"
    ],
    [
      "Mathématiques",
      "Coefficient de corrélation de Pearson",
      "r = cov(X,Y)/(σX σY)",
      "Deux séries de même taille et non constantes",
      "correlation([1,2,3],[2,4,6])",
      "math"
    ],
    [
      "Mathématiques",
      "Loi binomiale",
      "P(X=k) = C(n,k)p^k(1−p)^(n−k)",
      "n essais indépendants, probabilité constante",
      "binomiale(10,1/2,4)",
      "math"
    ],
    [
      "Mathématiques",
      "Loi de Poisson",
      "P(X=k) = e^(−λ) λ^k/k!",
      "λ ≥ 0, k entier positif ou nul",
      "poisson(3,2)",
      "math"
    ],
    [
      "Mathématiques",
      "Méthode de Newton",
      "xₙ₊₁ = xₙ − f(xₙ)/f′(xₙ)",
      "Dérivée non nulle et convergence locale",
      "newton_num(x^2-2,x,1)",
      "math"
    ],
    [
      "Mathématiques",
      "Divergence cartésienne",
      "div F = ∂Fx/∂x + ∂Fy/∂y + ∂Fz/∂z",
      "Champ suffisamment dérivable",
      "divergence([x,y,z],[x,y,z])",
      "math"
    ],
    [
      "Physique",
      "Loi d’Ohm",
      "U = RI",
      "Résistance idéale, unités V, Ω, A",
      "ohm(10,2)",
      "electricity"
    ],
    [
      "Physique",
      "Effet Joule",
      "E = RI²t",
      "Courant et résistance constants",
      "joule(10,2,3)",
      "electricity"
    ],
    [
      "Physique",
      "Force de Lorentz",
      "F = q(E + v × B)",
      "Charge ponctuelle, unités SI",
      "force_lorentz(2,[1,0,0],[0,0,0],[0,0,3])",
      "electricity"
    ],
    [
      "Physique",
      "Pression hydrostatique",
      "p = p₀ + ρgh",
      "Fluide incompressible au repos",
      "hydrostatique(1000,9.81,10,101325)",
      "physics"
    ],
    [
      "Physique",
      "Relation de Bernoulli",
      "p + ρv²/2 + ρgz = constante",
      "Écoulement idéal stationnaire, même ligne de courant",
      "bernoulli(100000,1000,0,0,2,0)",
      "physics"
    ],
    [
      "Physique",
      "Rendement de Carnot",
      "η = 1 − Tf/Tc",
      "Machine réversible, températures absolues",
      "carnot(600,300)",
      "physics"
    ],
    [
      "Physique",
      "Énergie au repos",
      "E₀ = mc²",
      "Masse au repos en kg",
      "energie_repos(1)",
      "physics"
    ],
    [
      "Physique",
      "Relation de De Broglie",
      "λ = h/p",
      "Quantité de mouvement non nulle",
      "de_broglie(1e-24)",
      "physics"
    ],
    [
      "Physique",
      "Énergie d’un photon",
      "E = hf",
      "Fréquence en hertz",
      "photon(5e14)",
      "physics"
    ],
    [
      "Chimie",
      "Loi de Beer-Lambert",
      "A = εℓC",
      "Solution diluée, unités cohérentes",
      "beer_lambert(100,1,0.01)",
      "chemistry"
    ],
    [
      "Chimie",
      "Conductivité ionique",
      "σ = Σ λᵢcᵢ",
      "Concentrations et conductivités molaires dans les unités du modèle",
      "conductivite([1,2],[3,4])",
      "chemistry"
    ],
    [
      "Chimie",
      "Relation de Henderson-Hasselbalch",
      "pH = pKa + log₁₀([A⁻]/[HA])",
      "Approximation tampon idéale",
      "tampon(4.76,1,1)",
      "chemistry"
    ],
    [
      "Chimie",
      "Cinétique d’ordre 1",
      "C(t) = C₀ exp(−kt)",
      "Constante de vitesse fixe",
      "ordre1(1,0.1,10)",
      "chemistry"
    ],
    [
      "Chimie",
      "Solubilité d’un sel 1:1",
      "s = √Ksp",
      "Eau pure idéale, pas de réaction secondaire",
      "solubilite(1e-10,[1,1])",
      "chemistry"
    ],
    [
      "Chimie",
      "Équation de Nernst",
      "E = E° − RT ln Q/(nF)",
      "Activités standardisées ; commande à 25 °C",
      "nernst(1,1,1)",
      "chemistry"
    ],
    [
      "SVT",
      "Indice de Shannon",
      "H = −Σ pᵢ ln(pᵢ)",
      "Fréquences relatives, logarithme naturel",
      "shannon([10,20,30])",
      "biology"
    ],
    [
      "SVT",
      "Indice de Gini-Simpson",
      "D = 1 − Σ pᵢ²",
      "Fréquences relatives",
      "simpson([5,5])",
      "biology"
    ],
    [
      "SVT",
      "Capture-recapture de Chapman",
      "N̂ = (M+1)(C+1)/(R+1) − 1",
      "Population fermée, hypothèses de capture homogène",
      "capture_recapture(9,9,4)",
      "biology"
    ],
    [
      "SVT",
      "Débit cardiaque",
      "Qc = FC × VES",
      "Fréquence en battements/min et VES en mL ; résultat en L/min",
      "debit_cardiaque(70,70)",
      "biology"
    ],
    [
      "SVT",
      "Distance par échographie",
      "d = vt/2",
      "Temps aller-retour, vitesse constante",
      "profondeur_echo(1500,2)",
      "physics"
    ],
    [
      "SVT",
      "Gradient géothermique",
      "G = ΔT/Δz",
      "Profondeur en km, température en °C",
      "gradient_geothermique(10,70,2)",
      "physics"
    ],
    [
      "SVT",
      "Distance sismique à vitesse constante",
      "d = Δt/(1/vS − 1/vP)",
      "Trajets supposés identiques, vitesses en km/s",
      "distance_sismique(6,3,10)",
      "physics"
    ],
    [
      "SVT",
      "Flux géothermique",
      "q = kG",
      "Conductivité W/(m·K), gradient K/km",
      "flux_geothermique(3,25)",
      "physics"
    ]
  ],
  "molecules": [
    [
      "Eau",
      "H2O",
      "O"
    ],
    [
      "Éthanol",
      "C2H6O",
      "CCO"
    ],
    [
      "Méthanol",
      "CH4O",
      "CO"
    ],
    [
      "Acétone",
      "C3H6O",
      "CC(=O)C"
    ],
    [
      "Acide éthanoïque",
      "C2H4O2",
      "CC(=O)O"
    ],
    [
      "Éthanoate d’éthyle",
      "C4H8O2",
      "CC(=O)OCC"
    ],
    [
      "Cyclohexane",
      "C6H12",
      "C1CCCCC1"
    ],
    [
      "Éthène",
      "C2H4",
      "C=C"
    ],
    [
      "Éthyne",
      "C2H2",
      "C#C"
    ],
    [
      "Ammoniac",
      "H3N",
      "N"
    ]
  ]
};
if(typeof module!=="undefined")module.exports=KnowledgeData;
