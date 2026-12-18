# Documentation du projet

Ce dossier rassemble tout ce qui n'est pas du code.

| Dossier | Contenu |
|---|---|
| `cours/` | Supports de cours et consignes du projet |
| `papiers/` | Articles de référence (UTA, clustering de préférences, etc.) |
| `rapport/` | Le rapport final et ses brouillons |
| `notes/` | Notes de travail : idées, essais, résultats intermédiaires |

## Index des documents

Ajoutez une ligne ici à chaque nouveau fichier, pour que tout le monde (Claude compris) sache ce qu'il contient.

| Fichier | Résumé en une phrase |
|---|---|
| `cours/Projet_ORRA_2026_27.pdf` | Sujet officiel (Auriau, Mousseau, 4 p.) : notations imposées, les trois étapes (MIP, implémentation sur dataset_4 avec étude de epsilon, heuristique sur les voitures), livrables et métriques. |
| `papiers/Jacquet-Lagreze_Siskos_EJOR_1982.pdf` | Article fondateur de la méthode UTA (EJOR 1982, 14 p.) : utilités marginales linéaires par morceaux estimées par programmation linéaire, avec variables d'erreur et analyse post-optimale. |

Guide du projet (3 pages, à lire en premier) : `guide/Guide_du_projet.pdf`. Il est régénéré par `guide/build_guide.py`
(nécessite `pip install reportlab` et les polices Segoe UI de Windows).

Notes de travail (dans `notes/`) :

| Fichier | Contenu |
|---|---|
| `synthese_documents.md` | Résumé détaillé du sujet et de l'article UTA |
| `constats_donnees.md` | Ce qu'on a mesuré sur les données et l'évaluation (tailles, plafond de 80 % sur les voitures, pièges des métriques) |
| `plan_heuristique.md` | Proposition de méthode pour `HeuristicModel`, alternatives et protocole de validation |
| `organisation.md` | Répartition en trois branches, règles git, calendrier, check final avant rendu |
| `installation.md` | Installation sous Windows, licence Gurobi, pièges rencontrés |
| `slides_cours.md` | Guide des 7 cours (slides locales, hors git) et lien avec le projet, surtout le cours UTA |

## Attention : les PDF ne vont pas sur GitHub

Le repo est un fork public et ne peut pas devenir privé. Le contenu de `cours/` et de `papiers/`
est donc ignoré par git (voir `.gitignore`) : on peut y déposer les fichiers en local, mais ils
ne partent jamais sur GitHub. Seuls les résumés écrits avec nos mots, dans le tableau ci-dessus,
sont versionnés. Chacun garde sa copie des PDF de son côté.
