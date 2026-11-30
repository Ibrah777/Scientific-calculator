# Scientific Calculator

Application scientifique indépendante pour les mathématiques, la physique, la chimie et les SVT. Le but est de réunir calcul exact, modèles scientifiques, visualisation et méthodes de résolution pour les études.

## Version 0.6 (expérimentale)

- Calcul symbolique avec SymPy, exécuté localement dans le navigateur grâce à Pyodide.
- Quatre espaces scientifiques et commandes spécialisées.
- Rendu mathématique MathML natif avec repli texte et LaTeX.
- Suites, statistiques descriptives, Taylor, gaz parfaits, projectiles, radioactivité, avancement, analyse ADN et croissance logistique.
- Graphiques interactifs 2D multicourbes, intersections, tangentes, surfaces 3D filaires et export PNG.
- Animation de projectile idéal, historique local, annulation d'un calcul.
- Module physique : conversions dimensionnelles, mécanique, circuits, optique, thermodynamique, relativité et photon.
- Chimie : ions, hydrates, conservation des charges, tableau périodique, composition, avancement, titrages, équilibres, Nernst et cinétique d’ordre 1.
- SVT : croisements mendéliens, ADN/ARN, traduction, diversité génétique, sélection, enzymologie, écologie, géologie et physiologie.
- Recherche des commandes par discipline.
- Base d'application web installable (PWA).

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
```

Voir [la documentation technique](docs/README.md) pour les limites et la publication.

## Objectifs

- Calcul exact et numérique, rendu mathématique, graphes 2D et 3D.
- Analyse dimensionnelle, mécanique, ondes et simulations.
- Stœchiométrie, titrages, réactions ioniques, molécules.
- Génétique, biologie, écologie, géologie et physiologie.
- Résolutions pédagogiques et tests de référence.

Le projet ne prétend pas encore atteindre la couverture ou la fiabilité des logiciels scientifiques professionnels.
