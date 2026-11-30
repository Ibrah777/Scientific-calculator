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
    "U": "Uranium"
  },
  "elementWeights": {
    "H": "1.0080",
    "C": "12.011",
    "Fe": "55.845"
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
      "Loi de Hooke",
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
