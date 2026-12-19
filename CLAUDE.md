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

## Socle commun (à lire avant de coder un modèle)

Tout ce que le MIP et l'heuristique partagent est dans le socle, intégré dans master le 18/12/2026. Rapport complet et
justification de chaque décision : `0_socle_commun/Socle_commun.pdf` (généré par `0_socle_commun/build_socle.py`).
Résumé : `0_socle_commun/notes_socle_commun.md`. Toute modification du socle passe par une pull request relue, tests verts.

## Arborescence

Un dossier par partie à la racine, chacun avec un `README.md` qui dit où est quoi :

- `0_socle_commun/` : rapport PDF du socle, son script, son résumé
- `1_mip/` : guide du rôle MIP ; y ranger formulation, étude de epsilon, résultats et figures du MIP
- `2_heuristique/` : `Heuristique.pdf`, guide, plan initial, `etudes/` (scripts d'étude), `resultats/` (CSV), `figures/`
- `3_evaluation/` : guide du rôle évaluation ; y ranger les comparaisons
- `4_rapport_et_oral/` : guide, rapport final et slides

Le code noté reste dans `python/` : `evaluation.py` n'ajoute que `python/` au chemin d'import et le sujet impose
les classes dans `python/models.py`. Tout module importé par un modèle va donc dans `python/`, jamais dans un dossier
de partie. Les scripts d'étude d'une partie ajoutent eux-mêmes `python/` à leur chemin.

- `python/models.py` : `BaseModel` (profs, ne pas toucher), `UTAClusterModel` (classe mère commune du socle),
  `TwoClustersMIP` et `HeuristicModel` (chacun n'écrit que `fit`)
- `python/uta.py` : maths UTA sans solveur (points de cassure, échelle, encodage linéaire, contrôles, epsilon, big-M)
- `python/common.py` : contrôle des paires, générateur aléatoire local, chronomètre, logs
- `python/experiments.py` : chargement, découpage identique à `evaluation.py`, mesure, journal `results/runs.csv`, CLI
- `python/synthetic.py` : données synthétiques à vérité connue
- `python/diagnostics.py` : mesures qui utilisent Z (marge maximale par cluster). Jamais importé par un modèle
- `python/plots.py` : figures communes (fonctions marginales)
- `python/heuristic.py` : briques de `HeuristicModel` (LP d'un groupe, séparabilité, initialisations, alternance)
- `results/runs.csv` : journal commun de toutes les expériences (écrit par `experiments.py`)
- `tests/` : tests pytest (`python -m pytest`), aussi lancés par GitHub Actions
- `python/data.py` : `Dataloader` (charge X, Y et Z)
- `python/metrics.py` : `PairsExplained` et `ClusterIntersection`
- `evaluation.py` : script de notation utilisé par les profs
- `data/dataset_4`, `data/dataset_10` : données synthétiques (git-lfs). `Z` = vrai cluster, **interdit pour l'apprentissage**, uniquement pour vérifier
- `notebooks/` : exemples fournis (`example.ipynb`, `loading_cars_data.ipynb`)
- `config/env.yml` : environnement conda `cs_td`. Toute nouvelle librairie doit y être ajoutée
- `docs/` : cours, papiers, guides communs, notes (voir `docs/README.md`). Les PDF de `docs/cours/` et `docs/papiers/` sont ignorés par git (repo public) : s'ils sont absents de la session, se fier aux résumés de `docs/README.md` ou demander à l'utilisateur de les renvoyer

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
`docs/notes/organisation.md`. Travail de l'heuristique : `2_heuristique/README.md`.
Séances : 18 décembre 2026 et 18 janvier 2027. Date de l'oral non annoncée.
Guide de projet (objectifs, rôles 1_MIP, 2_Heuristique, 3_Evaluation, calendrier, check de rendu) : `docs/guide/Guide_du_projet.pdf`.
Guides détaillés : `docs/guide/00_Comprendre_le_sujet.pdf`, puis un guide par rôle rangé dans le dossier de sa partie (`1_mip/Guide_MIP.pdf`, etc.), tous générés par `docs/guide/build_guides.py`. À lire avant de coder ou de piloter une IA.
Conventions UTA communes aux deux modèles, figées par le socle (`python/uta.py`) : L pièces égales sur [0, 1] (points
de cassure l/L), normalisation `u_i(0) = 0` et `somme des u_i(1) = 1`, monotonie croissante, epsilon par défaut **1e-4**
(et non 1e-3, voir Décisions), big-M = 1 + epsilon (jamais 1000), interface `fit(X, Y)` et `predict_utility(X)` de forme
(n_samples, n_clusters) fournie par `UTAClusterModel`.

## Avancement

À mettre à jour au fil du projet.

- [x] Environnement Python et licence Gurobi (poste de Maxime)
- [x] Chargeur de paires pour les voitures (`python/cars_data.py`)
- [x] Plan de l'heuristique et organisation d'équipe (`docs/notes/`)
- [x] Socle commun : module UTA, classe mère, harnais d'expériences, données synthétiques, tests, CI (`0_socle_commun/Socle_commun.pdf`)
- [ ] Formulation mathématique du MIP (dans `1_mip/`)
- [ ] Implémentation de `TwoClustersMIP`
- [ ] Validation sur `dataset_4`
- [x] Choix et implémentation de l'heuristique (branche `heuristique`, `2_heuristique/Heuristique.pdf`)
- [x] Validation sur `dataset_10` (test : pe 0,997, ci 0,979, environ 240 s)
- [x] Application aux données voitures (première analyse, `2_heuristique/etudes/cars_study.py`)
- [ ] Rapport
- [ ] Slides

## Décisions prises

Notez ici les choix de modélisation et leur justification (ex : formulation de l'objectif, valeur de epsilon, méthode d'initialisation de l'heuristique).

Décisions du socle commun (détail et preuves dans `0_socle_commun/Socle_commun.pdf`) :

- D1. Paramètres canoniques : tableau `values` (K, n, L+1) des `u_i^k(x_i^l)`. Les incréments (K, n, L) sont acceptés en
  entrée de `_set_solution`, jamais stockés.
- D2. Points de cassure l/L sur [0, 1], échelle apprise en `fit` (contient toujours [0, 1]), valeurs hors échelle
  ramenées à la borne. Mesure : avec les vrais clusters, L = 5 et 10 expliquent toutes les paires, L = 3, 4, 6, 8 non
  (données générées avec des points l/5).
- D3, D4. Normalisation par cluster et monotonie croissante. Les catégoriels one-hot des voitures n'exigent pas d'exception.
- D5. Utilité linéaire : `u_k(x_j) - u_k(y_j) = D[j] @ theta_k`, `D = pair_differences(...)`, colonnes i*(L+1)+l.
- D6. epsilon = 1e-4 par défaut. Raison : marge maximale atteignable avec les vrais clusters et L = 5 = 0,00099 sur le
  cluster le plus serré de dataset_4 (0,00242 sur dataset_10), donc 1e-3 est trop grand. Grille commune d'étude :
  `uta.EPSILON_GRID`. Conseil MIP : IntFeasTol = 1e-9.
- D7. big-M = `uta.big_m(epsilon)` = 1 + epsilon.
- D8. `UTAClusterModel` : `_prepare_fit`, puis méthode propre, puis `_set_solution(values=..., labels=..., **infos)`.
  time_limit = 300 s par défaut. gurobipy importé dans `fit` uniquement.
- D9. Plafond de ClusterIntersection avec les vraies fonctions (synthétique) : 0,52 si paires tirées au hasard (K = 2),
  1,00 si paires « disputées » (K = 2), 0,675 pour K = 3 « disputées ». Nos jeux n'ont aucune paire dominée.
- E2. Jamais de `np.random.seed` dans un modèle : `self.rng_` (graine 123). `experiments.evaluation_split` = découpage
  de `evaluation.py`.

Décisions de l'heuristique (détail, versions successives et pistes écartées : `2_heuristique/Heuristique.pdf`) :

- Méthode : k-means dont le centre est une UTA. Alternance « un LP par groupe (scipy HiGHS) / chaque paire au groupe
  de plus grande marge », arrêt à moins de 0,1 % de changements ou 20 tours.
- Départs : k-means sur les directions (X − Y)/||X − Y|| ; si un k-means répète un départ déjà vu (indice de Rand
  > 0,95), départ par K fonctions UTA aléatoires. 10 départs au plus, budget 240 s.
- Choix du départ sans Z : d'abord la part de paires expliquées (arrondie à 0,1 %), puis la séparabilité (marge maximale
  du groupe le moins cohérent). Mesuré : la séparabilité suit le ci (corrélation 0,97) ; l'écart 1er/2e groupe est un
  faux ami.
- Écartés : pelures, marge dans le LP, sous-échantillonnage, LP discriminant, partitions aléatoires.
- Voitures : `fit(X, Y, groups=choice_id)` met les 5 paires d'un choix dans le même groupe. pe y est gonflé par K
  (K fonctions au hasard font déjà 0,81 pour K = 3) : mesurer aussi la part de choix où un groupe classe la voiture
  choisie première, et comparer au hasard à K égal.
