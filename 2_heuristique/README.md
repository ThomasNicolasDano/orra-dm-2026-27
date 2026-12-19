# 2. Heuristique (`HeuristicModel`)

Branche `heuristique` (Maxime). Méthode retenue : un k-means dont le centre de chaque groupe est une fonction UTA,
plusieurs départs, choix du départ sans Z. Sur les 20 % de test de `dataset_10` : 99,7 % de paires expliquées,
indice de Rand 0,979, environ 4 minutes.

## Dans ce dossier

| Fichier | Contenu |
|---|---|
| `Heuristique.pdf` | **À lire en premier.** Construction pas à pas (V0 à V5), pistes écartées, voitures, limites |
| `Guide_heuristique.pdf` | Guide du rôle écrit avant de coder (objectif, étapes, pièges) |
| `plan_initial.md` | Plan de départ, gardé pour l'historique (le PDF dit ce qui a changé et pourquoi) |
| `etudes/heuristic_study.py` | Rejoue toutes les versions sur `dataset_4`, `dataset_10` et le synthétique (environ 15 min) |
| `etudes/cars_study.py` | Étude des voitures : K de 1 à 4, paires indépendantes ou groupées par choix |
| `resultats/` | Les CSV produits par ces deux scripts, d'où viennent tous les chiffres du PDF |
| `figures/` | Les figures du PDF |
| `build_heuristique.py` | Regénère le PDF à partir des CSV et des figures |

## Le code noté reste dans `python/`

`evaluation.py` importe `python/models.py`, qui doit trouver ses briques dans `python/`.

| Fichier | Contenu |
|---|---|
| `python/models.py` | Classe `HeuristicModel` (`fit` seulement, le reste vient du socle) |
| `python/heuristic.py` | Briques : LP d'un groupe, séparabilité, départs, alternance |
| `python/cars_data.py` | Paires de préférences des voitures |
| `tests/test_heuristic.py` | Tests de l'heuristique |

## Tout refaire, depuis la racine du dépôt

```bash
python 2_heuristique/etudes/heuristic_study.py
```

```bash
python 2_heuristique/etudes/cars_study.py
```

```bash
python 2_heuristique/build_heuristique.py
```

```bash
python python/experiments.py --model heuristic --dataset dataset_10 --split evaluation
```
