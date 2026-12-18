# CLAUDE.md

Contexte du projet pour Claude. Ce fichier est lu au début de chaque session : tenez-le à jour.

## Le projet

Projet de Decision Making (CentraleSupélec x Artefact, 2026-27). Repo forké depuis celui des
profs (MICS-Lab). On apprend des préférences par paires `X[i] ≻ Y[i]` émises par plusieurs
groupes de décideurs, et on veut à la fois retrouver les groupes (clustering) et apprendre une
fonction d'utilité additive UTA par groupe (fonctions marginales linéaires par morceaux).

Livrables :
1. `TwoClustersMIP` dans `python/models.py` : un MIP (Gurobi) qui fait clustering + UTA d'un coup, testé sur `data/dataset_4`.
2. `HeuristicModel` dans `python/models.py` : une heuristique qui passe à l'échelle (`data/dataset_10` et données voitures de choice-learn).
3. Un rapport : variables, contraintes et objectif du MIP clairement posés, démarche, résultats, pistes abandonnées.
4. Une présentation orale.

## Documents de référence

Le sujet officiel et l'article UTA (1982) sont résumés dans `docs/notes/synthese_documents.md`.
Les lire avant de toucher au MIP ou à l'heuristique : les notations du sujet (K, n, L, P, indices k, i, j, l,
`u_i^k(x_i^l)`) sont imposées et doivent se retrouver dans le code et le rapport. Le sujet demande aussi
d'étudier l'effet de `ε` et de recommander une valeur.

## Slides du cours

Les 7 cours (V. Mousseau, annotés « So What ») sont copiés en local dans `docs/cours/slides/`, avec leur texte extrait
dans `docs/cours/slides/texte/` (chercher dedans avec Grep plutôt que de lire les PDF). Ils sont **ignorés par git** et
absents des sessions cloud. Guide de lecture et lien avec le projet : `docs/notes/slides_cours.md`.
Le cours à consulter avant de coder le MIP ou l'heuristique est `S2_Slides_Synthesis_Criterion_MAVT_UTA` (programme
linéaire d'UTA, slides 17 à 25). Attention aux deux coquilles de sa slide 25 (monotonie à l'envers, `>` au lieu de `>= epsilon`).
Les rafraîchir : `powershell -ExecutionPolicy Bypass -File docs\cours\sync_slides.ps1` (script local, ignoré par git).

## Arborescence

- `python/models.py` : les modèles (c'est là que tout se passe)
- `python/data.py` : `Dataloader` (charge X, Y et Z)
- `python/metrics.py` : `PairsExplained` et `ClusterIntersection`
- `evaluation.py` : script de notation utilisé par les profs
- `data/dataset_4`, `data/dataset_10` : données synthétiques (git-lfs). `Z` = vrai cluster, **interdit pour l'apprentissage**, uniquement pour vérifier
- `notebooks/` : exemples fournis (`example.ipynb`, `loading_cars_data.ipynb`)
- `config/env.yml` : environnement conda `cs_td`. Toute nouvelle librairie doit y être ajoutée
- `docs/` : cours, papiers, rapport, notes (voir `docs/README.md`). Les PDF de `docs/cours/` et `docs/papiers/` sont ignorés par git (repo public) : s'ils sont absents de la session, se fier aux résumés de `docs/README.md` ou demander à l'utilisateur de les renvoyer

## Contraintes imposées par l'évaluation

- Lancement : `python evaluation.py data` (le chemin vers le dossier de données est passé en argument).
- `TwoClustersMIP(n_clusters=2, n_pieces=5)` puis `fit(X, Y)` sur `dataset_4`.
- `HeuristicModel(n_clusters=3)` puis `fit` sur 80 % de `dataset_10`, test sur les 20 % restants.
  `HeuristicModel.__init__(n_clusters=3, n_pieces=5)` accepte maintenant ces arguments (corrigé sur la branche `heuristique`).
- `predict_utility(X)` doit renvoyer un `np.ndarray` de forme `(n_samples, n_clusters)`.
- Ne pas modifier les signatures attendues par `evaluation.py`, `metrics.py` et `BaseModel`.
- Les profs relancent avec deux autres jeux de test : pas de valeurs codées en dur propres à nos données.

## Environnement et Gurobi

- En session cloud, `pip install gurobipy` donne une licence restreinte (2000 variables / 2000 contraintes) :
  OK pour de petits tests, insuffisant pour les grosses instances. Les gros runs se font en local avec la licence académique.
- Sous Windows, `config/env.yml` (export macOS) ne s'installe pas : utiliser `config/env_windows.yml`.
  Guide pas à pas dans `docs/notes/installation.md`.
- Poste de Maxime : environnement conda `cs_td` (Python 3.12, numpy 2.5, scipy, pandas, gurobipy 13.0.4, choice-learn 1.3.3),
  licence académique active jusqu'au 22/09/2027. La licence est pour Gurobi **13** : ne pas mettre à jour `gurobipy` en 14.
- Interpréteur : celui de l'environnement conda `cs_td` (le retrouver avec `conda env list`). Sous Windows, éviter
  `conda run` et les symboles `<` `>` dans les commandes pip (interprétés comme redirections par `cmd`).
- Les gros runs sont possibles en local sur 22 coeurs et 15 Go de RAM.

## Constats sur les données (détails dans `docs/notes/constats_donnees.md`)

- dataset_4 : 2000 paires, 4 critères, 2 clusters (le sujet annonce 400 paires). dataset_10 : 40 002 paires, 10 critères, 3 clusters.
- Voitures : 23 270 paires après transformation (`python/cars_data.py`). 20 % des paires ont des critères numériques
  identiques (voitures jumelles qui ne diffèrent que par type et fuel) : plafond de 80 % de paires expliquées sans type ni fuel.
- Séparer apprentissage et test des voitures par choix, pas par paire.
- `ClusterIntersection` est un indice de Rand (insensible à la numérotation). `predict_cluster` compare les différences
  d'utilité entre clusters : les utilités doivent être sur la même échelle.

## Conventions

- Code et noms de variables en anglais, commentaires et docstrings en français ou en anglais mais cohérents dans un même fichier.
- Docstrings au format numpy, comme dans le squelette.
- Fixer les graines aléatoires (`self.seed = 123`) pour que les résultats soient reproductibles.
- Les notations du MIP dans le code doivent correspondre à celles du rapport.

## Organisation git

- `master` : version propre qui passe `evaluation.py`.
- Claude travaille sur des branches `claude/...` ; on relit puis on merge.
- Commits courts et explicites, en français.

## Organisation

Trois branches : `heuristique` (Maxime), `mip`, `evaluation`. Répartition, règles git et calendrier :
`docs/notes/organisation.md`. Plan technique de l'heuristique : `docs/notes/plan_heuristique.md`.
Séances : 18 décembre 2026 et 18 janvier 2027. Date de l'oral non annoncée.
Guide de projet (objectifs, rôles 1_MIP, 2_Heuristique, 3_Evaluation, calendrier, check de rendu) : `docs/guide/Guide_du_projet.pdf`.
Guides détaillés dans le même dossier : `00_Comprendre_le_sujet`, `01_MIP`, `02_Heuristique`, `03_Evaluation`, `04_Rapport_et_oral` (PDF, générés par `build_guides.py`). À lire avant de coder ou de piloter une IA.
Conventions UTA communes aux deux modèles, à respecter : L pièces égales sur [0, 1] (points de cassure l/L), normalisation
`u_i(0) = 0` et `somme des u_i(1) = 1`, epsilon de départ environ 1e-3, big-M = 1 + epsilon (jamais 1000), interface
`fit(X, Y)` et `predict_utility(X)` de forme (n_samples, n_clusters). Option : module partagé `python/uta.py` (sans solveur).

## Avancement

À mettre à jour au fil du projet.

- [x] Environnement Python et licence Gurobi (poste de Maxime)
- [x] Chargeur de paires pour les voitures (`python/cars_data.py`)
- [x] Plan de l'heuristique et organisation d'équipe (`docs/notes/`)
- [ ] Formulation mathématique du MIP (dans `docs/rapport/`)
- [ ] Implémentation de `TwoClustersMIP`
- [ ] Validation sur `dataset_4`
- [ ] Choix et implémentation de l'heuristique
- [ ] Validation sur `dataset_10`
- [ ] Application aux données voitures
- [ ] Rapport
- [ ] Slides

## Décisions prises

Notez ici les choix de modélisation et leur justification (ex : formulation de l'objectif, valeur de epsilon, méthode d'initialisation de l'heuristique).
