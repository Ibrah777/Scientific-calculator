# Scientific Calculator

Application scientifique indépendante pour les mathématiques, la physique, la chimie et les SVT. Le but est de réunir calcul exact, modèles scientifiques, visualisation et méthodes de résolution pour les études.

## Phase 6 — Enrichissement pédagogique

Dans **Entraînement → Révision ciblée**, reprends les variantes ratées au premier essai ou dont tu as consulté directement la correction. La liste respecte les filtres de discipline et de difficulté. Une bonne réponse retire la variante de la liste sans modifier le score au premier essai ; consulter la correction ne suffit pas. Historique local, sans compte ni stockage de la réponse saisie. Ce premier lot est en validation.

Avec **Mini-série**, fais cinq exercices selon la discipline et la difficulté choisies. La compétence choisie n’est pas un filtre pour ce mode : les familles alternent quand le choix le permet. Le bilan distingue les réponses justes, les exercices à revoir, les corrections consultées et les passes. Passer une question ne change pas la progression locale ; les réponses évaluées et les corrections consultées y sont enregistrées comme dans le mode normal. La série et son bilan ne sont pas conservés après rechargement.

## Version 5.0 RC2 (validation en cours)

- Calcul symbolique avec SymPy, exécuté localement dans le navigateur grâce à Pyodide.
- Quatre espaces scientifiques et commandes spécialisées.
- Laboratoire avancé : 26 expériences, comparaison de scénarios, sauvegarde locale, import/export JSON, PNG et CSV ; intégration orbitale, collision, amortissement, diffraction, thermodynamique, chimie et SVT.
- Entraînement : 20 familles dans les quatre disciplines, variantes, indices, correction numérique avec unités et polynômes, statistiques locales. Solveur rationnel avec domaine, systèmes linéaires et quadratiques, stœchiométrie massique, multi-objectifs.
- Atelier scientifique : composition guidée d’équations, circuits par branches et molécules par atomes/liaisons ; export CSV et contrôle clavier des graphes, impression PDF des notebooks.
- Notebooks scientifiques : cellules texte/calcul, variables exactes, exécution séquentielle, graphiques et tableaux, bibliothèque locale et import/export JSON/TXT.
- Solveur d’énoncés contrôlés : données étiquetées avec unités, 22 relations, résolution en chaîne, données planétaires et masses molaires, phrases complètes limitées.
- Référentiel scientifique local : 201 fiches, recherche, sources, constantes, planètes, éléments, formules et molécules ; transfert vers la calculatrice.
- Bio-informatique et géophysique : alignements global/local, ORF, peptides, k-mers, SIR/SEIR, Lotka-Volterra, datation père-fille, sismologie, flux thermique et équilibre radiatif.
- Chimie organique : lecteur SMILES neutre limité, groupes fonctionnels, formules brutes, schémas de connectivité, solubilité, Gibbs, Van’t Hoff, Arrhenius et cinétique d’ordres 0–2.
- Physique avancée : analyse nodale DC/AC, puissances complexes, électromagnétisme, fluides, Carnot, travail isotherme, vis-viva, énergie relativiste, puits quantique et propagation des incertitudes.
- Géométrie analytique 2D/3D : produits vectoriels, distances, angles, projections, intersections, coniques et conversions de coordonnées ; constructions planes à échelles égales.
- Calcul multivariable : gradients, jacobiennes, hessiennes, divergence, rotationnel, intégrales itérées, points critiques ; EDO symboliques, Euler/RK4, transformées de Laplace et Fourier.
- Statistiques et numérique : régressions polynomiales, Pearson, quantiles, lois normale/binomiale/Poisson/exponentielle, intervalles de Student et Wilson, test t, Newton, dichotomie et Simpson.
- Mathématiques avancées : inéquations réelles, domaines, complexes, racines, division polynomiale, fractions partielles, rang, Gauss-Jordan, spectre, diagonalisation, séries et tableaux de variations rationnelles.
- Rendu mathématique MathML natif avec repli texte et LaTeX.
- Suites, statistiques descriptives, Taylor, gaz parfaits, projectiles, radioactivité, avancement, analyse ADN et croissance logistique.
- Graphiques interactifs 2D multicourbes, intersections, tangentes, surfaces 3D filaires et export PNG.
- Animation de projectile idéal, historique local, annulation d'un calcul.
- Module physique : conversions dimensionnelles, mécanique, circuits, optique, thermodynamique, relativité et photon.
- Chimie : ions, hydrates, conservation des charges, tableau périodique, composition, avancement, titrages, équilibres, Nernst et cinétique d’ordre 1.
- SVT : croisements mendéliens, ADN/ARN, traduction, diversité génétique, sélection, enzymologie, écologie, géologie et physiologie.
- Moteur pédagogique : résolution d’équations de degrés 1 et 2, dérivation par règles, primitives polynomiales, élimination de Gauss, vérifications et recherche de grandeurs dans des formules.
- Mode apprentissage : indices à la demande, correction masquée, export texte.
- Interpréteur français local : formulations prédéfinies, conversions, calcul symbolique, chimie et SVT ; aucun service d’IA distant.
- Laboratoire virtuel : 26 expériences réglables, courbes interactives, mesures théoriques et export PNG/CSV. Inclut la résonance RLC, l’orbite elliptique et le profil de Poiseuille.
- Recherche des commandes par discipline.
- PWA : guide intégré, relance du moteur, limite de temps des calculs, notification de mise à jour et cache séparé des ressources Python.

## Lancer le projet

Depuis la racine :

```bash
python -m http.server 8000 --directory docs
```

Ouvrir http://localhost:8000. Une connexion est nécessaire pour le premier chargement du moteur Python.

## Tests

```bash
python -m pip install sympy==1.13.3
python docs/engine.py
node tests/lab.test.js
node tests/ui.test.js
```

Voir [la documentation technique](docs/README.md) pour les limites et la publication.

## Objectifs

- Calcul exact et numérique, rendu mathématique, graphes 2D et 3D.
- Analyse dimensionnelle, mécanique, ondes et simulations.
- Stœchiométrie, titrages, réactions ioniques, molécules.
- Génétique, biologie, écologie, géologie et physiologie.
- Résolutions pédagogiques et tests de référence.

Le projet ne prétend pas encore atteindre la couverture ou la fiabilité des logiciels scientifiques professionnels.

## Validation avant version stable

La version 5.0 RC2 doit passer la batterie Python complète sur SymPy 1.13.3, les tests JavaScript, puis les essais sur navigateurs et appareils réels (installation, cache hors connexion et mises à jour). Les tests de structure ne remplacent pas les tests de bout en bout. Voir le [guide](docs/guide.html). Aucun résultat de validation non exécuté n'est considéré comme acquis.

## Correctifs et outils intégrés dans la 5.0 RC2

La validation des ordres de dérivation accepte l’ordre zéro et limite à 12 le total des ordres.


Éditeur mathématique guidé : douze modèles de commandes (fraction, puissance, racine, valeur absolue, logarithme, exponentielle, tangente, dérivée, intégrale, résolution, somme, parenthèses). La sélection est conservée dans le modèle ; compléter les arguments avant calcul. Limite de 500 caractères sur la saisie. Export TXT des calculs affichés, confirmation avant suppression de l’historique et conservation du mode de saisie d’origine. Ce lot attend la validation complète et les essais sur appareils.

### Éditeur de matrices

Grille numérique de 1 à 6 lignes et colonnes, avec décimaux et fractions ; génère les commandes `matrix`, `det`, `inverse`, `rang` et `echelon`. Les deux premières opérations de déterminant et inverse nécessitent une matrice carrée. La commande générée reste limitée à 500 caractères et doit être exécutée par le moteur. La grille ne prend pas en charge les expressions symboliques dans les cellules.

### Géométrie plane guidée

Cinq constructions paramétrables : distance entre deux points, cercle, projection orthogonale, translation et rotation autour de l’origine. Les coordonnées sont numériques, bornées à ±1 000 000 ; l’angle de rotation est saisi en degrés et converti en radians. La construction est envoyée au moteur existant pour le calcul et le tracé. Pas de manipulation des points à la souris à ce stade.

### Courbes implicites

`implicite(x^2+y^2-4,x,y,-3,3,-3,3)` trace approximativement F(x,y)=0 pour un polynôme réel de degré total ≤ 8. La grille de 41 × 41 points, le découpage triangulaire et l’interpolation linéaire produisent des segments affichés dans la fenêtre demandée (axes à échelle égale). Les tangences, racines isolées et composantes fines peuvent être manquées. Les fonctions transcendantes ou rationnelles ne sont pas prises en charge par cette commande.

### Contrôles de tracé

Les courbes 2D peuvent être masquées individuellement via leur légende. La grille et les marqueurs sont activables indépendamment, sans recalcul. Le PNG représente l’affichage courant ; le CSV conserve toutes les données, y compris les séries masquées et les séparations des segments implicites. Un test de l’interface utilise un canvas simulé.
