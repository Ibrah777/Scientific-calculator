# Calculatrice scientifique — 2.0 Alpha

Interface web en français, indépendante de la calculatrice console C# existante.

## Démarrage local

Depuis la racine du dépôt :

```sh
python -m http.server 8000 --directory docs
```

Ouvrir http://localhost:8000. Le premier démarrage nécessite Internet pour Pyodide 0.27.7 et SymPy. Le moteur tourne dans un Web Worker, avec une commande d'annulation. Le service worker met en cache les ressources après activation ; recharger en ligne et refaire un calcul avant d'essayer le mode hors connexion. La disponibilité hors ligne dépend du navigateur et de son quota.

## Vérification du moteur

```sh
python -m pip install sympy==1.13.3
python docs/engine.py
```

Six contrôles rapides sont lancés au démarrage du worker ; la batterie complète est réservée à la CI et aux tests locaux. Les expressions sont analysées avec une liste d'opérateurs/fonctions autorisés, pas avec eval. Les calculs peuvent cependant être coûteux ; utiliser Annuler au besoin.

## Publication

Pour GitHub Pages, sélectionner la branche main et le dossier /docs dans Settings → Pages. L'installation PWA dépend du navigateur. Sur iOS : Safari → Partager → Sur l'écran d'accueil. Aucune publication Pages n'est automatique dans cette version.

## Limites et suite

- Entrée structurée ou phrases françaises reconnues ; point décimal en mode commande, virgule décimale acceptée dans les phrases numériques. Angles en radians sauf exceptions documentées.
- Chimie : 118 symboles, masses atomiques usuelles arrondies pour les éléments renseignés, ions avec notation entre crochets, hydrates. Pas de calcul d’activité non idéale ni de données thermochimiques exhaustives.
- Graphes échantillonnés : zoom et déplacement sur les données existantes, 5 courbes maximum, intersections symboliques finies, tangentes et surfaces 3D filaires. Pas encore de tracé implicite ni de rééchantillonnage automatique au zoom.
- Résultats symboliques et étapes pour les fonctions pédagogiques dédiées ; pas encore de démonstration automatique générale ; rendu MathML natif avec accès au LaTeX et au texte lorsque disponible.
- Extension du catalogue d'unités et propagation dimensionnelle dans les expressions générales, statistiques avancées, génétique liée, modèles écologiques et physiologiques plus complexes à développer.
- Le mode hors connexion et l'installation doivent être testés sur de vrais appareils.

### Exemples graphiques

- `curves([sin(x),cos(x)],x,-6,6)` : plusieurs courbes.
- `intersection(x^2,1,x,-2,2)` : solutions sur un intervalle.
- `tangente(x^2,x,1,-2,2)` : tangente en x = 1.
- `surface(sin(x)*cos(y),x,y,-3,3,-3,3)` : surface 3D.
- `lancer(20,45)` : trajectoire idéale animée (vitesse en m/s, angle en degrés).

## Module physique (0.4)

Les arguments physiques sont des nombres en unités SI, sauf indication explicite. Les résultats utilisent les unités indiquées ; les modèles ne vérifient pas les unités des arguments numériques. Les conversions contrôlent en revanche les dimensions.

| Commande | Arguments et résultat |
|---|---|
| `convertir(90,"km/h","m/s")` | valeur, unité source, unité cible ; 25 m/s |
| `dimension("N*m")` | unité composée ; dimension en M, L, T, I, Θ, N (quantité de matière) |
| `convertir(20,"degC","K")` | température absolue ; degC, degF et K |
| `newton(m,a)` | kg, m/s² → N |
| `mrua(x0,v0,a,t)` | m, m/s, m/s², s → position finale (m) et vitesse |
| `pesanteur(m,h)` | kg, hauteur relative en m → J |
| `ressort(k,x)` | N/m, m → J |
| `pendule(l,g)` | m, m/s² → période (s), petits angles |
| `orbite(m,r)` | masse centrale kg, rayon m → période (s), orbite circulaire |
| `resistances([100,200],"serie")` | ohms ; mode serie ou parallele |
| `joule(r,i,t)` | ohms, A, s → J |
| `rc(r,cap,u,t)` | ohms, F, V, s → tension de charge (V) |
| `rlc(r,l,cap,f)` | ohms, H, F, Hz → module impédance série (ohms) |
| `snell(n1,n2,angle)` | indices optiques, angle en degrés → angle réfracté en degrés |
| `lentille(f,objet)` | distances algébriques en m → distance image (m) |
| `photon(f)` | Hz → J |
| `chaleur(m,cp,dt)` | kg, J/(kg*K), K → J |
| `rendement(utile,total)` | énergies de même unité → % |
| `lorentz(v)` | m/s → facteur gamma |
| `energie_repos(m)` | kg → J |
| `de_broglie(p)` | kg*m/s (norme) → m |

Unités : catalogue intégré de grandeurs courantes, produits/divisions/puissances entières explicites. Les conversions de température absolue sont traitées à part. Pas de calcul dimensionnel automatique sur les expressions symboliques générales ni de solveur de réseaux électriques arbitraires. Les résultats physiques reposent sur les hypothèses indiquées dans les étapes.

## Module chimie (0.5)

- `element("Fe")` : numéro atomique et masse atomique relative, si renseignée.
- `composition("CuSO4·5H2O")` : masse molaire et composition massique.
- `equilibre("Fe[2+]=Fe[3+]+e[-]")` : équilibre atomique et électrique. Les charges sont obligatoirement entre crochets ; fournir toutes les espèces (y compris H[+], H2O, e[-] si nécessaires). Ce calcul ne prédit pas la faisabilité chimique.
- `avancement_chimie("H2+O2=H2O",[4,1,0])` : quantités initiales en mol, dans l’ordre des espèces ; tableau à réaction totale.
- `concentration(n,v)` : mol et L ; `beer_lambert(epsilon,l,c)` : L/(mol·cm), cm, mol/L.
- `conductivite([lambda1,lambda2],[c1,c2])` : S·m²/mol et mol/m³.
- `ph_acide(c,pka)` : pKa facultatif (acide fort si absent), `ph_base(c)` : base forte monovalente, `tampon(pka,acide,base)` : approximation de Henderson-Hasselbalch.
- `titrage(ca,va,cb,vb,pka)` : acide monoprotique par base forte ; pKa facultatif, volumes en unités identiques, concentrations en mol/L ; courbe pH et équivalence. Modèle idéal à 25 °C.
- `quotient([-1,1],[0.2,0.4],3)` : activités sans dimension ; K facultatif.
- `nernst(e0,n,q)` : potentiel de réduction à 25 °C, n électrons, quotient de réaction.
- `ordre1(c0,k,t)` : cinétique d’ordre 1, concentration en mol/L, unités de temps compatibles.

Limites : pas d’auto-complétion des demi-réactions, acides polyprotiques, constantes thermochimiques universelles, effets d’activité ou prédiction moléculaire 3D. Le tableau périodique indique Z pour les 118 éléments ; les masses des radioéléments sans poids atomique standard ne sont pas inventées.

## Module SVT (0.6)

| Commande | Description |
|---|---|
| `croisement("AaBb","AaBb")` | 1 à 3 loci indépendants ; probabilités génotypiques et échiquier |
| `transcription("ATGC","codant")` | ADN 5′→3′ vers ARN ; mode codant par défaut ou matrice |
| `traduction("AUGGCUUAA")` | code génétique standard, cadre facultatif 0/1/2, * = stop |
| `mutations("ACGT","AGGT")` | comparaison de séquences ADN alignées de même longueur |
| `alleles(25,50,25)` | effectifs AA, Aa, aa ; fréquences et attentes Hardy-Weinberg |
| `selection(0.5,1,0.9,0.7,30)` | p initial, valeurs sélectives AA/Aa/aa de 0 à 1, générations |
| `enzyme(10,2,2)` | Vmax, Km, substrat ; vitesse initiale et courbe |
| `shannon([10,20,30])` | indice de Shannon, logarithme naturel |
| `simpson([5,5])` | indice de Gini-Simpson |
| `densite_population(100,20)` | effectif, surface km² |
| `capture_recapture(9,9,4)` | estimateur de Chapman ; marqués, capturés, recapturés |
| `datation(1/4,5730)` | fraction restante, demi-vie ; âge dans la même unité |
| `tectonique(100,1000000)` | distance km, durée années → cm/an |
| `gradient_geothermique(10,70,2)` | deux températures °C, différence de profondeur km |
| `profondeur_echo(1500,2)` | vitesse m/s, temps aller-retour s → m |
| `debit_cardiaque(70,70)` | fréquence par minute, volume d'éjection mL → L/min |
| `ventilation(12,500)` | fréquence par minute, volume courant mL → L/min |
| `potentiel_nernst(1,140,5)` | valence, concentrations interne/externe, température facultative K (310 par défaut) → mV |

Ces modèles servent à l'apprentissage ; pas de diagnostic ni de prédiction clinique. Le code génétique standard ne couvre pas toutes les exceptions mitochondriales ; pas d'alignement automatique ni de prédiction de structure protéique. Les graphes utilisent les données précalculées.

## Moteur pédagogique (0.7)

| Commande | Fonction |
|---|---|
| `resoudre(2*x+3,7,x)` | équation réelle polynomiale de degré 0, 1 ou 2 |
| `resoudre(x^2-5*x+6,0,x)` | discriminant, solutions et contrôle par substitution |
| `deriver_detail(sin(x)*x,x)` | règles somme, produit, puissance constante et compositions usuelles |
| `primitive_detail(3*x^2,x)` | primitive polynomiale, avec rappel de la constante arbitraire |
| `systeme_detail([[2,1],[1,-1]],[5,1])` | Gauss-Jordan, systèmes carrés jusqu’à 5 inconnues |
| `verifier(x^2-4,2,x)` | contrôle d’un candidat pour une expression égale à zéro |
| `verifier((x+1)^2,x^2+2*x+1)` | comparaison symbolique sur le domaine commun |
| `formule("ohm","I",[12,6])` | isolation de la grandeur cible, valeurs et unités, contrôle |

Pour `formule`, saisir les valeurs des variables restantes dans l'ordre suivant (en omettant la cible) :
- ohm : U (V), R (ohm), I (A)
- newton : F (N), m (kg), a (m/s²)
- cinetique : E (J), m (kg), v (m/s, norme)
- concentration : C (mol/L), n (mol), V (L)
- dilution : C1 (mol/L), V1 (L), C2 (mol/L), V2 (L)
- onde : v (m/s), f (Hz), lam (m)
- debit_cardiaque : Q (L/min), FC (1/min), VES (mL)

Le mode apprentissage masque le résultat jusqu’au clic sur « Afficher la correction ». Les commandes pédagogiques offrent des indices propres à la méthode ; les autres utilisent des indices génériques. L’export texte contient les étapes et contrôles disponibles, pas les graphiques. Ce système n’est pas un correcteur universel de copies, ni un moteur de démonstration général. La simplification symbolique ne préserve pas nécessairement les restrictions de domaine présentes dans l’entrée ; ne pas utiliser ces vérifications pour conclure à l’identité des domaines de définition.

## Interpréteur français (0.8)

Trois modes de saisie : automatique, question en français et commande scientifique. Le moteur reconnaît des formulations définies par des règles locales, sans API externe ni modèle de langage. La commande interprétée est affichée avant la correction.

Exemples :
- Calcule la dérivée de x² sin(x).
- Résous 2x+3=7
- Calcule l'intégrale de x^2 entre 0 et 3
- Factorise x^2-5x+6
- Trace sin(x) entre -3 et 3
- Convertis 250 km/h en m/s
- Convertis 20 °C en K
- Équilibre la réaction H2 + O2 = H2O
- Calcule le pH d'un acide fort de 0,001 mol/L
- Calcule le croisement génétique AaBb avec AaBb
- Traduis ARN AUGGCUUAA
- Trouve l'âge d'une roche dont il reste 25 % de l'isotope initial, demi-vie de 5730 ans

Une demande incomplète ou non reconnue doit être reformulée. Ne pas confondre cet interpréteur avec un assistant capable de comprendre un énoncé quelconque. Les produits implicites usuels tels que 2x sont reconnus en mode français, mais xy est ambigu et doit être écrit x*y. Les noms de variables réservés aux constantes du moteur ne peuvent pas servir d'inconnues. La résolution symbolique générale ne préserve pas nécessairement les restrictions de domaine initiales.

## Laboratoire virtuel (0.9)

Ouvrir `lab.html` depuis la calculatrice. Les neuf expériences sont indépendantes de Pyodide et utilisent des calculs JavaScript locaux. Chaque expérience propose des paramètres bornés, un graphique, des valeurs théoriques, un curseur de lecture, une animation du curseur et des exports PNG/CSV.

| Expérience | Modèle |
|---|---|
| Pendule | Petits angles, oscillation non amortie |
| Masse-ressort | Oscillateur harmonique idéal |
| Circuit RC | Charge, tension aux bornes de R et C |
| Optique | Snell-Descartes, réflexion totale |
| Ondes | Superposition de deux sinusoïdes |
| Titrage | Acide fort/base forte, bilan de charge à 25 °C |
| Enzymologie | Michaelis-Menten |
| Sélection naturelle | Fréquences alléliques par génération |
| Proies-prédateurs | Lotka-Volterra, intégration RK4 en logarithmes |

L'animation parcourt le graphique en six secondes : elle ne représente pas nécessairement le temps physique réel. Les modèles sont idéalisés, sans mesure réelle ni précision garantie hors des bornes proposées. Le solveur écologique utilise un pas fixe de 0,01 et ne fournit pas d'estimation d'erreur numérique. Les expériences ne constituent pas un simulateur de circuits arbitraires.

Tests : `node tests/lab.test.js`.

## Stabilisation 1.0 RC1

- Arguments textuels autorisés uniquement dans les positions prévues par les fonctions dédiées ; pas de chaînes injectées dans les fonctions SymPy génériques.
- Limites sur certains exposants et taille des entiers ; arrêt des calculs après 45 s, redémarrage du worker.
- Cache versionné de l'application, cache séparé pour Pyodide, bouton de mise à jour et guide intégré.
- Les tests UI vérifient la syntaxe JS, les liens, les identifiants, le manifeste et les fichiers du cache. Exécuter `node tests/ui.test.js`.
- La version est candidate, pas stable : exécuter les tests Python sous la version SymPy épinglée, tester le navigateur, iOS/Android et le mode hors connexion. Le connecteur GitHub utilisé écrit du texte UTF-8 ; l'icône SVG existante ne garantit pas la disponibilité de l'installation sur tous les navigateurs.

## Mathématiques avancées (1.1)

| Commande | Fonction |
|---|---|
| `inegalite(x^2,"<",4,x)` | ensemble des solutions réelles d'une inéquation, opérateurs <, <=, >, >=, != |
| `domaine(sqrt(x-1),x)` | domaine réel de continuité de l'expression simplifiée |
| `domaine_fraction(x-1,x-1,x)` | exclusions du dénominateur fourni séparément |
| `complexe(3+4*I)` | partie réelle, imaginaire, module, argument, conjugué et forme polaire |
| `racines_complexes(1,4)` | racines n-ièmes, 1 ≤ n ≤ 20 |
| `division_poly(x^3+1,x+1,x)` | quotient, reste et contrôle |
| `fractions_partielles(1/(x*(x+1)),x)` | décomposition en éléments simples |
| `poly_racines((x-1)^2*(x+2),x)` | racines complexes et multiplicités, degré ≤ 12, lorsque SymPy sait les représenter |
| `rang([[1,2],[2,4]])` | rang |
| `echelon([[1,2],[3,4]])` | forme échelonnée réduite |
| `valeurs_propres([[2,1],[1,2]])` | spectre et multiplicités |
| `diagonalisation([[2,1],[1,2]])` | matrices P et D, vérification AP = PD |
| `serie_infinie(1/2^k,k,1)` | convergence et somme symbolique si disponible |
| `variations(x^2-4*x+3,1,x)` | dérivée, intervalles, signes et limites |

Les matrices sont bornées à 6 × 6, le spectre et la diagonalisation à 4 × 4 numériques. Les variations sont limitées aux fractions de polynômes à coefficients rationnels de degré maximal 8. Elles conservent les zéros du dénominateur fourni, mais pas les restrictions déjà effacées à l'intérieur d'un argument simplifié. Les limites et signes peuvent rester indéterminés. Les inéquations et séries non résolues doivent être traitées comme telles. La commande domaine calcule un domaine de continuité, pas le domaine de définition universel d'une expression quelconque. Les nouveaux calculs ne constituent pas une preuve générale de la validité mathématique.

## Statistiques et analyse numérique (1.2)

| Commande | Fonction |
|---|---|
| `descriptives([1,2,3,4,5])` | 11 indicateurs, variance descriptive et corrigée |
| `quantile([1,2,3,4],1/4)` | quantile type 7 par interpolation |
| `correlation([1,2,3],[2,4,6])` | Pearson |
| `regression([1,2,3],[2,4,6],1)` | moindres carrés, degré 1 à 5 ; résidus, R², RMSE, courbe et observations |
| `normale(1.96)` | CDF normale, moyenne et écart-type facultatifs |
| `normale_intervalle(-1,1)` | probabilité entre les bornes, moyenne et écart-type facultatifs |
| `normale_quantile(0.975)` | quantile normal |
| `poisson(3,2)` | P(X = k), lambda et k |
| `binomiale_cdf(10,1/2,4)` | P(X ≤ k), n, p, k |
| `exponentielle(2,1)` | P(X ≤ t), lambda et t |
| `ic_moyenne([10,12,13,11,14],0.95)` | intervalle t bilatéral |
| `ic_proportion(45,100,0.95)` | intervalle de Wilson |
| `test_student([10,12,13,11,14],10,0.05)` | test t bilatéral à un échantillon, p-valeur |
| `newton_num(x^2-2,x,1)` | Newton, résidu et itérations, tolérance facultative |
| `dichotomie(x^2-2,x,1,2)` | encadrement d'une racine, tolérance facultative |
| `integrale_num(sin(x),x,0,pi,100)` | Simpson composite avec comparaison à 2n subdivisions |

Les séries sont limitées à 200 valeurs (la taille maximale de saisie/AST peut imposer une limite plus faible). Régression par équations normales sur abscisses centrées et mises à l'échelle ; données très mal conditionnées ou coûteuses non garanties. Pas d'extrapolation garantie. Le test t suppose des observations indépendantes et une population normale ou une approximation asymptotique appropriée. Les intervalles ne sont pas des probabilités a posteriori du paramètre. Newton est local ; la dichotomie et Simpson exigent que SymPy établisse la continuité sur l'intervalle de l'expression interprétée. Les arrondis et indicateurs d'erreur ne sont pas des garanties certifiées. Les calculs peuvent être interrompus après 45 secondes.

## Calcul multivariable et équations différentielles (1.3)

| Commande | Fonction |
|---|---|
| `partielle(x^2*y,x)` | dérivée partielle, ordre facultatif 1 à 8 |
| `gradient(x^2+y^2,[x,y])` | gradient colonne |
| `jacobienne([x*y,x+y],[x,y])` | matrice jacobienne |
| `hessienne(x^2+y^2,[x,y])` | matrice des dérivées secondes |
| `divergence([x,y,z],[x,y,z])` | divergence cartésienne |
| `rotationnel([-y,x,0],[x,y,z])` | rotationnel cartésien |
| `integrale_multiple(x+y,[x,y],[[0,1],[0,1]])` | intégration double ou triple, de l'intérieur vers l'extérieur |
| `points_critiques(x^2-y^2,[x,y])` | points stationnaires isolés et test hessien local |
| `edo(y,t,y,0,1)` | Y′ = f(t,Y), temps et valeur initiaux |
| `edo2(0,1,0,t,0,1,0)` | Y″ + aY′ + bY = f(t), coefficients constants ; t0, Y0, Y′0 |
| `euler_num(y,t,y,0,1,1,10)` | Euler explicite, t0, y0, t final, nombre de pas |
| `rk4_num(y,t,y,0,1,1,100)` | Runge-Kutta classique d'ordre 4 |
| `systeme_rk4([v,-y],t,[y,v],0,[1,0],10,200)` | système de 1 à 4 EDO du premier ordre |
| `laplace(exp(-2*t),t,p)` | transformée unilatérale et conditions de convergence |
| `inverse_laplace(1/p,p,t)` | inverse causale |
| `fourier(exp(-pi*x^2),x,k)` | transformée avec noyau exp(−2πikx) |
| `inverse_fourier(exp(-pi*k^2),k,x)` | transformée inverse |

Le calcul vectoriel se limite aux coordonnées cartésiennes. Les points critiques sont restreints aux polynômes rationnels à deux variables de degré maximal 4 et aux ensembles finis symboliquement résolubles ; la classification est locale. Le solveur EDO symbolique peut renvoyer des solutions implicites ou échouer ; les domaines et l'unicité ne sont pas prouvés. Euler et RK4 utilisent un pas fixe (1 à 2000 pas), sans estimation d'erreur certifiée ou solveur de systèmes raides. Les transformées suivent les conventions de SymPy, avec conditions de convergence à contrôler ; un objet non évalué n'est pas une solution explicite. Les listes de variables doivent utiliser des symboles non réservés, par exemple t, x, y, v, p, k.

## Géométrie analytique et vectorielle (1.4)

| Commande | Fonction |
|---|---|
| `produit_scalaire([1,2],[3,4])` | produit scalaire 2D ou 3D |
| `produit_vectoriel([1,0,0],[0,1,0])` | produit vectoriel 3D |
| `produit_mixte([1,0,0],[0,1,0],[0,0,1])` | volume orienté |
| `distance_points([0,0],[3,4])` | distance euclidienne |
| `angle_vecteurs([1,0],[1,1])` | angle non orienté, radians et degrés |
| `projection([2,3],[1,0])` | projection orthogonale sur une direction |
| `droite_intersection([0,0],[1,1],[0,2],[1,-1])` | deux droites A+λu, B+μv, en 2D ou 3D |
| `plan_droite([0,0,0],[0,0,1],[0,0,2],[0,0,1])` | droite A+λu, plan de point B et normale n |
| `plans_intersection([1,0,0],[1,0,0],[0,2,0],[0,1,0])` | deux plans définis chacun par point et normale |
| `distance_plan([0,0,3],[0,0,1],[0,0,1])` | point A, point B du plan, normale n |
| `distance_droite([0,3],[0,0],[1,0])` | point A, point B de la droite, direction u |
| `cercle([1,2],3)` | équation, aire, périmètre et dessin |
| `sphere([0,0,0],2)` | équation, aire et volume |
| `conique("ellipse",[0,0],3,2)` | ellipse, hyperbole ou parabole à axes alignés |
| `rotation2d([1,0],pi/2)` | rotation directe en radians ; centre facultatif |
| `translation([1,2],[3,4])` | translation |
| `coordonnees([1,pi/2],"polaire","cartesien")` | conversions sans changement de dimension |

Conventions : coordonnées polaires (r, θ), cylindriques (ρ, θ, z), sphériques (r, θ, φ) avec φ colatitude depuis +z. Tous les angles sont en radians. Les points et vecteurs ont des coordonnées numériques réelles finies. Pour les coniques, fournir les demi-axes positifs a et b ; la parabole est y−cy=(x−cx)²/(4a), avec b=0. Les constructions planes emploient des échelles égales ; les droites et coniques non bornées ne sont dessinées que sur des portions finies. La géométrie 3D fournit les résultats algébriques, sans moteur de construction 3D interactif dédié. Le tracé est échantillonné et non une preuve.

## Physique avancée (1.5)

| Commande | Fonction |
|---|---|
| `circuit_noeuds(3,[[1,2,100],[2,0,100]],[[1,0,10]],[])` | analyse nodale modifiée, tensions, courants et puissances |
| `impedance_rlc(10,0.01,1e-6,1000)` | impédance série RLC complexe ; C=0 signifie condensateur absent |
| `puissance_ac(10+5*I,20)` | puissance complexe pour impédance Z et tension efficace U |
| `coulomb(1e-6,-1e-6,0.1)` | force radiale signée, charges C et distance m |
| `champ_electrique(1e-6,0.1)` | champ radial dans le vide |
| `force_lorentz(2,[1,0,0],[0,0,0],[0,0,3])` | q, vitesse, champ électrique, champ magnétique |
| `induction(100,0,0.01,0.1)` | nombre de spires, flux initial/final Wb, durée s |
| `hydrostatique(1000,9.81,10,101325)` | densité kg/m³, g, profondeur, pression de référence facultative |
| `archimede(1000,0.01)` | densité, volume déplacé, g facultatif |
| `bernoulli(100000,1000,0,0,2,0)` | p1, rho, v1, z1, v2, z2, g facultatif |
| `reynolds(1000,1,0.01,0.001)` | rho, vitesse, longueur, viscosité dynamique |
| `poiseuille(100,0.001,1,0.001)` | delta p, rayon, longueur, viscosité dynamique |
| `carnot(600,300)` | rendement (fraction), températures absolues K |
| `travail_isotherme(1,300,1,2)` | n, T, V1, V2, travail fourni par le gaz parfait |
| `vis_viva(5.972e24,7e6,7e6)` | masse centrale, distance et demi-grand axe, orbite elliptique |
| `energie_relativiste(1,0.8*c)` | énergie cinétique relativiste |
| `puits_quantique(1,9.109e-31,1e-9)` | n, masse, largeur du puits infini 1D |
| `propagation(x*y,[x,y],[2,3],[0.1,0.2])` | incertitude-type combinée, variables indépendantes |

Circuit : n (2 à 8), liste des branches d'impédance [a,b,Z], liste des sources de tension [a,b,E], liste des sources de courant [a,b,J]. Les nœuds sont numérotés de 0 à n−1 ; 0 est la masse. Courants positifs de a vers b et tension V(a)−V(b). Une source de tension de 0 V représente un court-circuit idéal. Au plus 20 branches et 5 sources de tension. Le solveur accepte des valeurs finies complexes (I unité imaginaire) et vérifie le rang du système ; aucun composant non linéaire ni source dépendante. En AC : phaseurs efficaces et fréquence commune, pas de balayage fréquentiel automatique. Les puissances complexes sont calculées selon la convention récepteur.

Les constantes physiques mesurées sont arrondies. Les modèles de fluides sont idéalisés, la thermodynamique se limite aux transformations spécifiées, et l'incertitude est linéarisée sans covariance. Les valeurs sont pédagogiques, pas certifiées pour la conception technique.

### Laboratoire physique (1.5 Alpha 2)

Trois expériences supplémentaires portent le total à douze : résonance RLC série (fréquence normalisée, facteur de qualité, bande passante), orbite elliptique autour d'une masse ponctuelle avec paramètre gravitationnel terrestre (distance au centre en fonction de l'anomalie vraie, période et vitesse au périastre), écoulement de Poiseuille (profil radial, débit et nombre de Reynolds calculé avec une masse volumique de 1000 kg/m³). L'orbite ne modélise ni la surface du corps central ni les collisions ; l'angle n'est pas le temps. Le nombre de Reynolds est indicatif, et le débit laminaire théorique ne doit pas être utilisé en régime turbulent. Les simulations restent des modèles pédagogiques, non des outils de conception certifiés.

## Chimie organique et moléculaire (1.6)

| Commande | Fonction |
|---|---|
| `molecule("CCO")` | formule brute, masse molaire, cycles, motifs et schéma topologique |
| `molecule_nom("éthanol")` | recherche dans un catalogue local |
| `insaturation("C6H6")` | indice d'insaturation pour formule neutre CHNO/halogènes |
| `isomeres_formule("CCO","COC")` | comparaison des formules, sans preuve d'isomérie |
| `solubilite(1e-10,[1,1])` | solubilité idéale en eau pure |
| `solubilite_ion_commun(1e-10,[1,1],[0.1,0])` | dissolution idéale avec concentrations initiales |
| `gibbs(10000,20,300)` | ΔH J/mol, ΔS J/(mol K), T K |
| `constante_equilibre(-5000,298.15)` | K à partir de ΔG° et T |
| `van_t_hoff(2,10000,298.15,320)` | K1, ΔH°, T1, T2 |
| `arrhenius(1e6,50000,298.15)` | A, Ea J/mol, T K |
| `cinetique_ordre(0.1,0.2,100,2)` | C0, k, t, ordre 0/1/2, courbe de concentration |

Le sous-ensemble SMILES accepte C, N, O, F, Cl, Br, I, liaisons simples/doubles/triples, branches et cycles 1–9, avec 40 atomes lourds maximum. Pas de notation aromatique, charges, isotopes, complexes métalliques, stéréochimie, validation de stabilité chimique, canonisation ni nomenclature universelle. Les noms proposés correspondent à une chaîne identique du catalogue et non à une identification exhaustive. Les groupes fonctionnels sont des motifs heuristiques. Le schéma 2D montre la connectivité et non des angles, longueurs de liaison ou conformations calculés ; chevauchements possibles pour les graphes complexes. Les modèles thermodynamiques supposent les unités spécifiées, les modèles de solubilité négligent les activités non idéales et réactions secondaires ; les solutions initialement sursaturées ne sont pas traitées en précipitation.

## Bio-informatique et sciences de la Terre (1.7)

| Commande | Fonction |
|---|---|
| `alignement("ACGT","AGT")` | Needleman-Wunsch global ou Smith-Waterman avec option "local", score +2/-1/-2 |
| `orf("ATGAAATAA")` | six cadres, ORF complets, longueur minimale facultative en acides aminés |
| `proteine("MKLAV")` | composition et masse molaire moyenne approximative |
| `kmers("ACGTACGT",2)` | fréquences de motifs chevauchants |
| `sir([990,10,0],0.3,0.1,100,300)` | S,I,R initiaux ; beta, gamma, durée, pas |
| `seir([990,0,10,0],0.3,0.2,0.1,100,300)` | S,E,I,R initiaux ; beta, sigma, gamma, durée, pas |
| `lotka_volterra([40,9],0.6,0.025,0.0125,0.4,10,100)` | proies/prédateurs, alpha,beta,delta,gamma, durée et pas |
| `datation_fille(1,3,5730)` | isotope père restant, fille finale, demi-vie, fille initiale facultative |
| `distance_sismique(6,3,10)` | vitesses P et S km/s, retard s ; distance hypocentrale approchée |
| `energie_sismique(6)` | ordre de grandeur d'énergie radiée en J |
| `flux_geothermique(3,25)` | conductivité W/(m K), gradient K/km, résultat mW/m² |
| `climat_equilibre(1361,0.3)` | irradiance W/m², albédo, émissivité facultative ; température effective K |

Les séquences sont courtes (400 caractères au plus, et limite globale de saisie de 500 caractères). Alphabet non ambigu, pas de bases dégénérées, alignement d'une paire seulement ; score de gap linéaire et pas de test de significativité. Les ORF utilisent le code standard, ATG et stop standard ; pas de prédiction de gènes. Masse des protéines non modifiées seulement. SIR/SEIR supposent population fermée, mélange homogène et taux constants ; les courbes sont fictives et ne prédisent aucune épidémie. RK4 à pas fixe, pas de précision garantie. La datation suppose un système fermé et une fille stable. Les estimations sismiques supposent des trajets et vitesses idéalisés, sans localisation réelle. Le bilan climatique à zéro dimension ne représente pas la dynamique du climat.

## Référentiel scientifique (1.8)

Ouvrir [knowledge.html](knowledge.html). 173 fiches : 13 constantes, 8 planètes, 118 éléments (symboles, noms français et numéros atomiques), 24 formules et 10 molécules. Sources BIPM, NIST CODATA 2022, NASA NSSDCA, CIAAW 2024, OpenStax et PubChem. Les fiches sont un index pédagogique, pas une base exhaustive ; 84 masses atomiques abrégées nominales CIAAW 2024 sont incluses ; consulter CIAAW pour les incertitudes et les cas sans masse standard. Le moteur historique utilise encore ses propres valeurs arrondies. Les données mesurées et arrondies sont nominales. Recherche et données locales, références externes consultables en ligne.

Commandes : `constante("G")`, `planete("Mars")`, `planete("Terre","gravite")`. Champs : masse (kg), diametre (km), densite (kg/m³), gravite (m/s²), periode (jours), distance (km). Le lien d'une fiche préremplit une commande, sans exécution automatique. Le moteur conserve ses symboles historiques (e = nombre d'Euler, notamment). Tests : `node tests/knowledge.test.js`.

## Solveur d'énoncés (1.9)

En mode automatique ou français : `Calcule la vitesse en km/h ; distance = 150 km ; durée = 2 h`. En mode commande : `probleme("Calcule la force ; masse = 500 g ; acceleration = 4 m/s^2")`.

Le moteur extrait les grandeurs explicitement étiquetées, convertit leurs unités, construit une chaîne bornée de relations (22 règles), présente les substitutions et vérifie les relations dont toutes les données sont renseignées. Les résultats peuvent être convertis dans une unité demandée. Les modèles sont scalaires et supposent les conditions pédagogiques des relations : vitesse moyenne, vitesse constante si utilisée pour l'énergie cinétique, circuit continu idéal, chaleur sans changement de phase. Pas de résolution générale des contraintes ni de choix de modèle à partir d'une situation ambiguë.

Exemples :
- Calcule l’énergie électrique ; tension = 12 V ; résistance = 6 ohm ; durée = 2 min
- Calcule la concentration ; masse soluté = 18 g ; soluté = H2O ; volume = 1 L
- Quel est le poids d’un objet de 10 kg sur Mars ?
- Une voiture parcourt 150 km en 2 h. Quelle est sa vitesse moyenne en km/h ?
- Une résistance de 2 kohm est soumise à une tension de 12 V. Quelle est l'intensité en mA ?
- Quelle est la gravité sur Mars ?

Catalogue des grandeurs : masse, vitesse, acceleration, force, poids, gravite, distance, duree, energie cinetique, tension, resistance, intensite, puissance, energie electrique, quantite de matiere, volume, concentration, masse molaire, masse solute, frequence, longueur d'onde, masse volumique, volume objet, chaleur, capacite thermique massique, variation de temperature. Les accents sont facultatifs. Les unités restent sensibles à la casse. Les données nommées issues de la NASA et du moteur de masse molaire sont des valeurs nominales, pas des mesures exactes.

Les formulations libres sont reconnues seulement par des gabarits explicites. Le solveur n'est ni un LLM, ni un moteur de compréhension universelle, ni un outil de validation de dimensionnement professionnel. Il ne garantit pas de découvrir toutes les contradictions indirectes, ne traite pas les incertitudes automatiquement, et ne doit pas être utilisé pour des modèles non couverts. Les tests Python complets restent un prérequis à la stabilisation.

## Notebooks scientifiques (2.0 Alpha)

Ouvrir [notebook.html](notebook.html). Créer un notebook, choisir sa discipline et ajouter des cellules texte ou calcul. Exemple : `a := 1/3`, puis `a*3`, ou `plot(a*x^2,x,-3,3)`. Affectations scalaires finies uniquement, 40 variables maximum ; les noms de constantes et fonctions sont réservés. Les phrases françaises restent indépendantes des variables. L'exécution rejoue toutes les cellules précédentes dans un worker isolé, puis s'arrête à la première erreur ; les résultats obsolètes sont effacés lors de l'édition. Tracés 2D statiques, tableaux, LaTeX en source, étapes et schémas moléculaires ; les surfaces 3D restent dans la calculatrice.

20 notebooks maximum, 60 cellules par notebook, 500 caractères par calcul et 10 000 par note, avec limites supplémentaires du stockage navigateur. Autosauvegarde locale ; export/import JSON version 1 (sans résultats, sans exécution automatique), rapport TXT des résultats affichés. Pas de synchronisation cloud, collaboration, exécution Python arbitraire, rendu Markdown ou export PDF. Les données restent sur l'appareil sauf export explicite ; Pyodide/SymPy sont téléchargés au premier chargement. Tester le mode hors connexion sur l'appareil. La validation Python complète et les essais navigateur restent nécessaires avant une version stable.

## Phase 3 — candidate 3.0 RC1

Branche de validation : atelier de composition d'équations (six gabarits), circuits linéaires (schéma de connectivité par branches) et molécules neutres (graphe vers SMILES limité), commandes transférées sans exécution automatique. Graphiques : coordonnées du curseur, navigation clavier et CSV, y compris les échantillons de surface. Impression des notebooks via le navigateur, avec notes, résultats et tableaux. Les masses atomiques du moteur utilisent désormais les valeurs nominales du référentiel ; les éléments sans poids atomique standard ne reçoivent pas de masse inventée. Dérivations bornées.

Ces changements constituent une première candidate de la phase 3. Éditeur mathématique guidé, pas un WYSIWYG général ; constructeur de circuits non standardisé, pas un simulateur SPICE ; molécules sans stéréochimie ou optimisation 3D ; PDF produit par le dialogue d'impression, pas un moteur PDF natif. L'enrichissement massif du référentiel, le rendu 3D avancé, l'installation vérifiée multi-appareils et la validation complète restent à faire. Ne pas considérer la version comme professionnelle avant les résultats de CI et les essais réels.

Le référentiel atteint 201 fiches (52 formules). `python tests/reference_engine.py` exécute toutes les commandes proposées et contrôle la cohérence des masses atomiques.

## Phase 4 — Advanced Scientific Problem Solver (4.0 RC1)

Nouvelles commandes : `equation_rationnelle("x/x","1",x)`, `inequation_rationnelle("1/x",">","0",x)` (grammaire rationnelle textuelle, degré maximal 6, valeurs interdites conservées) ; `systeme_lineaire([x+y-3,x-y-1],[x,y])` (1–8 équations, 1–5 inconnues, rang et paramétrisation) ; `systeme_quadratique([x^2+y^2-5,x-y-1],[x,y])` (deux inconnues, degré total ≤2, solutions réelles explicites des systèmes de dimension zéro) ; `reaction_masses("H2+O2=H2O",[4.032,31.998,0])` (masses initiales en g, réaction supposée totale, espèces neutres, bilan nominal) ; `problemes("Calcule intensité | puissance ; tension = 12 V ; resistance = 6 ohm")` (2–4 objectifs, résolution par chaînes de règles, pas de solveur de contraintes général) ; `reponse_numerique(10,1000,"cm","m")` ; `corriger_exercice("newton(2,3)","6","N","N")`.

Le solveur d'énoncés ajoute 18 relations : dilution, pression, profondeur, période, charge, énergie potentielle, datation et fréquence relative. Les unités an, ka et Ma utilisent l'année julienne conventionnelle. Les données doivent être étiquetées ; modèles idéalisés, pas de compréhension universelle ni de validation des hypothèses par IA. Les cibles multiples partagent les données mais sont résolues par chaînes distinctes. Les systèmes algébriques ordinaires utilisent les expressions déjà simplifiées, pas de garantie de domaine initial ; utiliser le solveur rationnel pour les exclusions.

[Entraînement](exercices.html) : 20 familles, 3 niveaux, 4 disciplines, variantes reproductibles par graine, indices, réponses numériques (0,1 % relatif, zéro exact) et polynômes (égalité exacte dans le domaine traité). La correction est effectuée par le moteur, non par une estimation JS. Historique local des 200 dernières premières tentatives par variante (une révélation compte comme non réussie). Pas de notation officielle, pas de synchronisation cloud. Tests Python, générateurs JS et navigateur automatisés.

## Phase 5 — Advanced Scientific Simulations (5.0 RC2)

Le laboratoire passe à 26 modèles (12 historiques, 14 nouveaux). Projectile à frottement linéaire, collision 1D, oscillateur amorti, réponse indicielle RLC, orbite terrestre par velocity-Verlet, diffraction de deux fentes, gaz parfait isotherme/adiabatique, calorimétrie isolée, cinétique réversible, titrage d'acide faible, Arrhenius, dérive Wright-Fisher, SIR et croissance logistique. Solutions analytiques lorsqu'elles sont disponibles ; intégration numérique à pas fixe pour l'orbite et le SIR. Les erreurs de conservation affichées ne constituent pas une estimation rigoureuse de l'erreur globale.

La recherche couvre toutes les disciplines. Les scénarios (20 maximum, stockage navigateur) sont validés à l'import et peuvent être comparés au scénario courant du même modèle ; courbes de référence pointillées et valeurs de référence dans les indicateurs. Export des réglages JSON, courbes PNG/CSV. L'orbite cartésienne conserve l'échelle des axes et n'utilise pas le curseur temporel. Les modèles restent pédagogiques, avec hypothèses explicites ; aucun solveur CFD, FEM, SPICE général, simulation moléculaire ou prévision médicale réelle. Les comparaisons de courbes ne sont pas des animations physiques des objets.

### Intégration de la stabilisation

La 5.0 RC2 réunit le laboratoire avancé et les correctifs de la branche de stabilisation 4.0 RC2 : dérivation, éditeurs guidés, courbes implicites, commandes de tracé et historique.
