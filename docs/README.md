# Calculatrice scientifique — 0.4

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

La même batterie est lancée au démarrage du worker. Les expressions sont analysées avec une liste d'opérateurs/fonctions autorisés, pas avec eval. Les calculs peuvent cependant être coûteux ; utiliser Annuler au besoin.

## Publication

Pour GitHub Pages, sélectionner la branche main et le dossier /docs dans Settings → Pages. L'installation PWA dépend du navigateur. Sur iOS : Safari → Partager → Sur l'écran d'accueil. Aucune publication Pages n'est automatique dans cette version.

## Limites et suite

- Entrée structurée, point décimal, multiplication explicite et radians.
- Chimie : éléments courants, espèces neutres, pas encore d'ions ni d'hydrates.
- Graphes échantillonnés : zoom et déplacement sur les données existantes, 5 courbes maximum, intersections symboliques finies, tangentes et surfaces 3D filaires. Pas encore de tracé implicite ni de rééchantillonnage automatique au zoom.
- Résultats symboliques et étapes pour les fonctions pédagogiques dédiées ; pas encore de démonstration automatique générale ; rendu MathML natif avec accès au LaTeX et au texte lorsque disponible.
- Extension du catalogue d'unités et propagation dimensionnelle dans les expressions générales, tableaux d'avancement nommés, statistiques avancées, génétique mendélienne, géologie et physiologie à développer.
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
