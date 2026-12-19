# 0. Socle commun

Ce que le MIP et l'heuristique partagent : conventions UTA, classe mère, harnais de mesure, données synthétiques, tests.
Intégré dans master le 18 décembre 2026. Toute modification passe par une pull request relue, tests verts.

## Dans ce dossier

| Fichier | Contenu |
|---|---|
| `Socle_commun.pdf` | Le rapport complet (12 pages) : chaque décision, pourquoi, ses conséquences, où elle est codée |
| `notes_socle_commun.md` | Résumé d'une page et mode d'emploi rapide |
| `build_socle.py` | Regénère le PDF : `python 0_socle_commun/build_socle.py` |

## Le code du socle reste dans `python/`

`evaluation.py` n'ajoute que `python/` au chemin d'import et le sujet impose les classes dans `python/models.py`.
Tout module importé par un modèle doit donc rester dans `python/`.

| Fichier | Rôle |
|---|---|
| `python/uta.py` | Mathématiques UTA : points de cassure, échelle, encodage des paires, contrôles, epsilon, big-M |
| `python/models.py` | `UTAClusterModel`, la classe mère commune (le MIP et l'heuristique n'écrivent que `fit`) |
| `python/common.py` | Contrôle des paires, générateur aléatoire, chronomètre, logs |
| `python/experiments.py` | Chargement, découpage identique à `evaluation.py`, mesure, journal `results/runs.csv` |
| `python/synthetic.py` | Données synthétiques à vérité connue |
| `python/diagnostics.py` | Mesures qui utilisent Z (jamais importé par un modèle) |
| `python/plots.py` | Figures des fonctions marginales |
| `tests/` | Tests pytest : `python -m pytest` |
