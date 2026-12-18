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
  Attention : le squelette actuel de `HeuristicModel.__init__` ne prend pas `n_clusters`, il faudra l'ajouter.
- `predict_utility(X)` doit renvoyer un `np.ndarray` de forme `(n_samples, n_clusters)`.
- Ne pas modifier les signatures attendues par `evaluation.py`, `metrics.py` et `BaseModel`.
- Les profs relancent avec deux autres jeux de test : pas de valeurs codées en dur propres à nos données.

## Environnement et Gurobi

- En session cloud, `pip install gurobipy` donne une licence restreinte (2000 variables / 2000 contraintes) :
  OK pour de petits tests, insuffisant pour les grosses instances. Les gros runs se font en local avec la licence académique.
- Python 3.12, numpy, gurobi 11 (voir `config/env.yml`).

## Conventions

- Code et noms de variables en anglais, commentaires et docstrings en français ou en anglais mais cohérents dans un même fichier.
- Docstrings au format numpy, comme dans le squelette.
- Fixer les graines aléatoires (`self.seed = 123`) pour que les résultats soient reproductibles.
- Les notations du MIP dans le code doivent correspondre à celles du rapport.

## Organisation git

- `master` : version propre qui passe `evaluation.py`.
- Claude travaille sur des branches `claude/...` ; on relit puis on merge.
- Commits courts et explicites, en français.

## Avancement

À mettre à jour au fil du projet.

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
