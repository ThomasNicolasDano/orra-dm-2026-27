# Organisation de l'équipe

## Répartition en trois branches

| Branche | Responsable | Périmètre | Fichiers principaux |
|---|---|---|---|
| `heuristique` | Maxime | `HeuristicModel`, jeu voitures, figures et analyse des clusters | `python/models.py` (classe HeuristicModel), `python/heuristic.py`, dossier `2_heuristique/` |
| `mip` | coéquipier 1 | formulation et code de `TwoClustersMIP`, étude de epsilon | `python/models.py` (classe TwoClustersMIP), dossier `1_mip/` |
| `evaluation` | coéquipier 2 | validation, comparaisons, métriques en plus, figures, squelette du rapport et des slides | `evaluation.py`, `python/metrics.py`, `notebooks/`, dossiers `3_evaluation/` et `4_rapport_et_oral/` |

Le rapport et l'oral sont communs : chacun écrit la partie qui correspond à sa branche, le coéquipier 2 assemble.

## Éviter les conflits

1. `python/models.py` est touché par deux personnes (MIP et heuristique). Chacun reste **dans sa classe** et ne reformate
   pas le reste du fichier. Si un code commun est utile, le mettre dans un nouveau fichier (comme `cars_data.py`).
2. Ne pas modifier les signatures attendues par `evaluation.py`, `metrics.py` et `BaseModel` sans prévenir les deux autres.
3. `config/env.yml` : quand on ajoute une librairie, le dire dans le groupe, car un seul fichier est partagé.
4. Commits courts, messages clairs, `git pull` avant de commencer et `git push` à la fin de chaque séance de travail.

## Socle commun

Le code partagé (conventions UTA, classe mère `UTAClusterModel`, harnais d'expériences, données synthétiques, tests) a été
développé sur la branche `socle-commun` puis intégré dans master le 18 décembre 2026. Justifications :
`0_socle_commun/Socle_commun.pdf`. Règles :

1. Toutes les branches partent de master **après** cette intégration. La branche `heuristique`, créée avant, fait
   `git merge master`. Les branches `mip` et `evaluation` se créent avec `git switch -c mip master`.
2. Toute modification de `python/uta.py`, `python/common.py`, `python/experiments.py`, `python/synthetic.py`, de la classe
   `UTAClusterModel` ou de `tests/` passe par une pull request relue par un autre membre, avec `python -m pytest` vert.
3. Chaque chiffre du rapport vient de `python/experiments.py` et figure dans `results/runs.csv`.

## Flux git

```
master   (toujours propre, passe evaluation.py)
  ├─ heuristique
  ├─ mip
  └─ evaluation
```

1. Travailler sur sa branche. Pousser souvent : `git push -u origin <branche>` la première fois, ensuite `git push`.
2. Quand une étape est stable (le code tourne, `evaluation.py` ne plante pas), l'intégrer dans master. Le plus simple est
   une pull request sur GitHub, relue par un autre membre.
3. Après chaque intégration dans master, les deux autres font `git merge master` dans leur branche pour rester à jour.
4. Les PDF du cours et des articles ne vont jamais sur GitHub (le dépôt est public, la règle est dans `.gitignore`).
   Chacun garde sa copie dans `docs/cours/` et `docs/papiers/`.

## Calendrier

Séances encadrées : **18 décembre 2026** (déjà passée) et **18 janvier 2027** (8h15 à 11h30). La date de l'oral n'est
pas encore annoncée : à surveiller sur Edunao.

| Période | Objectif |
|---|---|
| 19 décembre au 5 janvier | première version de chaque branche : MIP codé sur dataset_4 (pe et ci mesurés), heuristique qui tourne sur dataset_10, pipeline d'évaluation et chargement des voitures |
| 5 au 17 janvier | comparaison MIP contre heuristique sur dataset_4, étude de epsilon, rédaction du rapport, intégration dans master, tests à froid depuis un clone neuf |
| 18 janvier | séance : analyse des voitures, slides, 30 minutes de restitution croisée (chacun explique les trois parties), vérification finale |

Le jalon dur : arriver le 18 janvier avec les deux modèles qui tournent. Le détail des rôles et des conventions communes
(points de cassure, normalisation, epsilon, big-M) est dans le PDF `docs/guide/Guide_du_projet.pdf`.

## Check final avant rendu

1. Clone neuf du dépôt, environnement recréé, `python -m pytest` vert, `python evaluation.py data` passe de bout en bout.
2. Toute nouvelle librairie est dans `config/env.yml`.
3. Le rapport pose clairement variables, contraintes et objectif du MIP avec les notations du sujet.
4. Le code ne contient aucune valeur propre à nos données (les profs testent sur un autre jeu).
5. Aucun PDF du cours dans le dépôt.
