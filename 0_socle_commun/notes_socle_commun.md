# Socle commun : résumé

Le détail (pourquoi chaque décision, conséquences, preuves chiffrées) est dans `Socle_commun.pdf` (même dossier).

## Ce qui est commun

| # | Décision | Où |
|---|---|---|
| D1 | Solution = tableau `values` (K, n, L+1) des `u_i^k(x_i^l)` | `uta.UTAFunctions` |
| D2 | L pièces égales, points l/L sur [0, 1], échelle apprise et bornée | `uta.CriteriaScale` |
| D3 | `u_i^k(x_i^0) = 0` et `somme_i u_i^k(x_i^L) = 1` pour chaque cluster | `uta.check_values` |
| D4 | Fonctions marginales croissantes au sens large | `uta.check_values` |
| D5 | `u_k(x_j) - u_k(y_j) = D[j] @ theta_k` avec un seul encodage | `uta.pair_differences` |
| D6 | epsilon = 1e-4 par défaut, grille commune `uta.EPSILON_GRID` | `uta.DEFAULT_EPSILON` |
| D7 | big-M = 1 + epsilon | `uta.big_m` |
| D8 | Classe mère `UTAClusterModel` : seul `fit` change | `models.py` |
| D9 | Lire ClusterIntersection avec son plafond | `experiments.evaluate` |
| E1 à E7 | Un fichier par rôle, graine locale, Gurobi importé dans `fit`, harnais unique, synthétique, tests, règles git | voir PDF |

## Écrire `fit`

```python
def fit(self, X, Y):
    X, Y = self._prepare_fit(X, Y)        # contrôles, échelle, self.rng_
    D = self._pair_differences(X, Y)      # ou basis="increments"
    eps, M = self.epsilon, big_m(self.epsilon)
    # ... méthode propre au modèle ...
    return self._set_solution(values=values, labels=assignment, status=..., objective=...)
```

## Commandes

```bash
python -m pytest
```

```bash
python python/diagnostics.py
```

```bash
python python/experiments.py --model mip --dataset synthetic --pairs 150 --clusters 2
```

```bash
python python/experiments.py --model heuristic --dataset dataset_10 --split evaluation
```

```bash
python 0_socle_commun/build_socle.py
```
