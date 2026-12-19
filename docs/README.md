# Documentation du projet

Ce dossier rassemble la documentation commune à tout le monde. Le travail propre à chaque partie (rapports, études,
résultats, guide du rôle) est dans les dossiers de la racine : `0_socle_commun/`, `1_mip/`, `2_heuristique/`,
`3_evaluation/`, `4_rapport_et_oral/`, chacun avec son `README.md`.

| Dossier | Contenu |
|---|---|
| `cours/` | Supports de cours et consignes du projet |
| `papiers/` | Articles de référence (UTA, clustering de préférences, etc.) |
| `guide/` | Guide du projet et guide « Comprendre le sujet » |
| `notes/` | Notes de travail : idées, essais, résultats intermédiaires |

## Index des documents

Ajoutez une ligne ici à chaque nouveau fichier, pour que tout le monde (Claude compris) sache ce qu'il contient.

| Fichier | Résumé en une phrase |
|---|---|
| `cours/Projet_ORRA_2026_27.pdf` | Sujet officiel (Auriau, Mousseau, 4 p.) : notations imposées, les trois étapes (MIP, implémentation sur dataset_4 avec étude de epsilon, heuristique sur les voitures), livrables et métriques. |
| `papiers/Jacquet-Lagreze_Siskos_EJOR_1982.pdf` | Article fondateur de la méthode UTA (EJOR 1982, 14 p.) : utilités marginales linéaires par morceaux estimées par programmation linéaire, avec variables d'erreur et analyse post-optimale. |

Guides du projet, dans `guide/` :

- `Guide_du_projet.pdf` : vue d'ensemble (3 pages), à lire en premier.
- `00_Comprendre_le_sujet.pdf` : ce qu'on modélise, notations, métriques, données, pièges.
- Les guides par rôle (objectif, choix de modélisation, étapes, pièges, repères, comment piloter une IA) sont rangés
  dans le dossier de leur partie : `1_mip/Guide_MIP.pdf`, `2_heuristique/Guide_heuristique.pdf`,
  `3_evaluation/Guide_evaluation.pdf`, `4_rapport_et_oral/Guide_rapport_et_oral.pdf`.

Ils sont régénérés par `guide/build_guide.py` et `guide/build_guides.py` (kit de mise en page : `guide/guide_kit.py`).
Il faut `pip install reportlab` et les polices Segoe UI de Windows. Les chiffres « repères » viennent de prototypes jetables : à refaire avec le vrai code.

Socle commun : `../0_socle_commun/Socle_commun.pdf` (rapport autosuffisant, 12 pages : chaque décision commune, pourquoi,
conséquences, où dans le code, et l'orchestration de la suite). Généré par `0_socle_commun/build_socle.py`
(`pip install reportlab`, polices Segoe UI sous Windows, Liberation ou DejaVu sous Linux).

Heuristique : `../2_heuristique/Heuristique.pdf` (5 pages : construction pas à pas de `HeuristicModel`, de la méthode naïve
à la méthode retenue, pistes écartées, voitures). Généré par `2_heuristique/build_heuristique.py` à partir des CSV
de `2_heuristique/resultats/`.

Notes de travail (dans `notes/`) :

| Fichier | Contenu |
|---|---|
| `synthese_documents.md` | Résumé détaillé du sujet et de l'article UTA |
| `constats_donnees.md` | Ce qu'on a mesuré sur les données et l'évaluation (tailles, plafond de 80 % sur les voitures, pièges des métriques) |
| `organisation.md` | Répartition en trois branches, règles git, calendrier, check final avant rendu |
| `installation.md` | Installation sous Windows, licence Gurobi, pièges rencontrés |
| `slides_cours.md` | Guide des 7 cours (slides locales, hors git) et lien avec le projet, surtout le cours UTA |

## Attention : les PDF ne vont pas sur GitHub

Le repo est un fork public et ne peut pas devenir privé. Le contenu de `cours/` et de `papiers/`
est donc ignoré par git (voir `.gitignore`) : on peut y déposer les fichiers en local, mais ils
ne partent jamais sur GitHub. Seuls les résumés écrits avec nos mots, dans le tableau ci-dessus,
sont versionnés. Chacun garde sa copie des PDF de son côté.
