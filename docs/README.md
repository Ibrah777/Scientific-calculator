# Calculatrice scientifique — 0.3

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

Pour GitHub Pages, sélectionner la branche main et le dossier /docs dans Settings → Pages après intégration de cette branche. L'installation PWA dépend du navigateur. Sur iOS : Safari → Partager → Sur l'écran d'accueil. Aucune publication Pages n'est automatique dans cette version.

## Limites et suite

- Entrée structurée, point décimal, multiplication explicite et radians.
- Chimie : éléments courants, espèces neutres, pas encore d'ions ni d'hydrates.
- Graphes échantillonnés : zoom et déplacement sur les données existantes, 5 courbes maximum, intersections symboliques finies, tangentes et surfaces 3D filaires. Pas encore de tracé implicite ni de rééchantillonnage automatique au zoom.
- Résultats symboliques et étapes pour les fonctions pédagogiques dédiées ; pas encore de démonstration automatique générale ; rendu MathML natif avec accès au LaTeX et au texte lorsque disponible.
- Conversion dimensionnelle, tableaux d'avancement nommés, statistiques avancées, génétique mendélienne, géologie et physiologie à développer.
- Le mode hors connexion et l'installation doivent être testés sur de vrais appareils.

### Exemples graphiques

- `curves([sin(x),cos(x)],x,-6,6)` : plusieurs courbes.
- `intersection(x^2,1,x,-2,2)` : solutions sur un intervalle.
- `tangente(x^2,x,1,-2,2)` : tangente en x = 1.
- `surface(sin(x)*cos(y),x,y,-3,3,-3,3)` : surface 3D.
- `lancer(20,45)` : trajectoire idéale animée (vitesse en m/s, angle en degrés).
