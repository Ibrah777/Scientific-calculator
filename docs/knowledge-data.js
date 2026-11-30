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
  }
};
if(typeof module!=="undefined")module.exports=KnowledgeData;
