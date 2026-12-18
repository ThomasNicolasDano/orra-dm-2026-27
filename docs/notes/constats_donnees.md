# Constats sur les données et l'évaluation

Mesurés le 18 décembre 2026 sur le clone local. À relire avant de concevoir un modèle.

## Jeux de données synthétiques

| | dataset_4 | dataset_10 |
|---|---|---|
| Paires (P) | **2000** (le sujet annonce 400) | **40 002** |
| Critères (n) | 4 | 10 |
| Clusters (K) | 2, de 1000 paires chacun | 3, de 13 334 paires chacun |
| Valeurs | toutes dans [0, 1] | toutes dans [0, 1] |
| Valeurs manquantes | aucune | aucune |
| Paires avec X = Y | aucune | aucune |

Conséquences :

1. Les critères sont déjà normalisés dans [0, 1] : les points de cassure des fonctions marginales peuvent être des
   points régulièrement espacés de 0 à 1.
2. Les clusters sont parfaitement équilibrés. C'est vrai des données d'entraînement. Le nouveau jeu de test des profs
   suivra probablement le même format, sans garantie.
3. dataset_4 a 5 fois plus de paires que dans le sujet. Un MIP avec une variable binaire par paire et par cluster
   fait 4000 binaires : plus difficile à résoudre que prévu, à tester tôt.

4. **Aucune paire dominée** (aucune alternative meilleure sur tous les critères) et différences moyennes X − Y de
   signes opposés d'un cluster à l'autre : les paires ont été choisies pour opposer les clusters.
5. **Les données viennent de fonctions UTA à 5 pièces de points l/5.** Avec les vrais clusters, L = 5 et L = 10
   expliquent toutes les paires ; L = 1, 2, 3, 4, 6, 8 non (`python python/diagnostics.py`).
6. **La marge disponible est petite** : plus grande marge atteignable par cluster avec L = 5 : 0,00218 et 0,00099
   (dataset_4), 0,00402, 0,00242 et 0,00360 (dataset_10). Un epsilon de 1e-3 est déjà trop grand pour dataset_4.
7. Une seule fonction UTA pour toutes les paires a une marge maximale de −0,19 (dataset_4) et −0,22 (dataset_10) :
   le clustering est indispensable.

## Jeu de données voitures (choice-learn, `load_car_preferences`)

1. 4654 choix, chacun parmi 6 voitures. Chaque choix donne 5 paires (voiture choisie contre chacune des 5 autres),
   soit **23 270 paires**.
2. Critères numériques : price, range, acc, speed, pollution, size, space, cost, station. Critères nominaux :
   type (6 valeurs) et fuel (4 valeurs). Attributs du client : college, hsg2, coml5.
3. **Les voitures vont par paires de jumelles.** Les alternatives 1 et 2, 3 et 4, 5 et 6 ont exactement les mêmes
   critères numériques et ne diffèrent que par type et fuel. Résultat : 20 % des paires (4654) ont X = Y sur tous les
   critères numériques. **Avec les seuls critères numériques, aucun modèle ne peut expliquer plus de 80 % des paires.**
   Pour dépasser ce plafond il faut utiliser type et fuel.
4. Les paires d'un même choix sont corrélées : séparer apprentissage et test **par choix** (`meta["choice_id"]`), pas par paire.
5. Quatre critères sont « plus petit = meilleur » (price, acc, pollution, cost). `python/cars_data.py` les inverse
   pour que « plus grand = meilleur » partout. C'est notre lecture des données : à vérifier dans la documentation de
   choice-learn avant de la citer dans le rapport.

Le chargeur est `python/cars_data.py` (`load_cars_pairs`). Auto-test : `python python/cars_data.py`.

## Évaluation (`evaluation.py`, `metrics.py`)

1. **PairsExplained** : une paire est expliquée si au moins un cluster vérifie `U(x) - U(y) > 0` (strictement).
   Plus il y a de clusters, plus c'est facile : ne jamais comparer deux modèles à nombres de clusters différents.
2. **ClusterIntersection** est un indice de Rand : il ne dépend pas de la numérotation des clusters, pas besoin
   d'aligner les clusters appris avec `Z`.
3. `predict_cluster` choisit le cluster où `U(x) - U(y)` est le plus grand : les utilités des clusters doivent donc
   être **sur la même échelle** (convention UTA : utilité totale normalisée à 1).
4. L'heuristique est testée sur 20 % de `dataset_10` mis de côté (tirage fixé par `np.random.seed(123)`) :
   elle doit **généraliser**, pas seulement ajuster.
5. Les profs relancent avec un nouveau jeu de même format : aucune valeur propre à nos données ne doit être codée en dur.
6. L'état au départ : `python evaluation.py data` plante tant que les modèles sont des squelettes vides
   (`predict_utility` renvoie `None`).
