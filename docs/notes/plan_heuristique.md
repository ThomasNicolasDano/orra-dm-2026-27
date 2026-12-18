# Plan de l'heuristique (`HeuristicModel`)

Branche : `heuristique`. Fichier : `python/models.py`, classe `HeuristicModel` (et `python/cars_data.py` pour les voitures).
**Document historique (plan initial).** La méthode a été implémentée et testée : la version retenue, les écarts à ce
plan et leurs raisons sont dans `docs/heuristique/Heuristique.pdf`.

## Objectif

Apprendre K fonctions d'utilité additives UTA (une par cluster) et affecter chaque paire à un cluster, sur des données
trop grosses pour le MIP : dataset_10 (40 002 paires, 10 critères, K = 3) et voitures (23 270 paires).
Doit rester interprétable (le sujet le valorise) et passer `python evaluation.py data`.

## Représentation commune des utilités

Pour chaque critère i, on découpe [0, 1] en L morceaux égaux et on écrit

`u_i(x) = somme sur l de  delta_{i,l} * clip((x - b_{l-1}) / (b_l - b_{l-1}), 0, 1)`

avec `delta_{i,l} >= 0` (utilité croissante) et `somme de tous les delta = 1` (normalisation UTA : u_i(0) = 0, somme des
u_i(1) = 1). Les inconnues sont les `delta` : n x L par cluster. L'utilité d'une paire est **linéaire** en `delta`,
donc ajuster un cluster à des paires fixées est un programme linéaire. C'est exactement la structure de l'article UTA.

## Option recommandée : alternance affectation / programme linéaire

C'est un k-means où le « centre » d'un cluster est une fonction UTA.

1. **Initialisation.** Regrouper les vecteurs de différence `d = X - Y` (k-means++ sur les `d` normalisés) : des paires
   du même décideur ont des différences orientées de façon proche. Plusieurs initialisations aléatoires (graine fixée).
2. **Ajustement.** Pour chaque cluster, résoudre un LP : minimiser la somme des écarts `s_j >= 0` sous
   `U_k(x_j) - U_k(y_j) + s_j >= epsilon`. Solveur : `scipy.optimize.linprog` (HiGHS), sans licence, rapide à cette taille.
3. **Réaffectation.** Chaque paire va au cluster qui l'explique le mieux (plus grande marge `U_k(x) - U_k(y)`).
4. Répéter 2 et 3 jusqu'à stabilité de l'objectif, garder la meilleure des initialisations.

Pourquoi ce choix : il reprend le formalisme du sujet, donne des fonctions marginales lisibles, passe à l'échelle
(des LP à quelques centaines de variables utiles) et se compare bien au MIP sur dataset_4.
Risque : minima locaux, d'où les initialisations multiples.

## Alternatives à garder en tête

1. **Mélange à affectation douce (EM / gradient).** Probabilité d'appartenance par softmax, perte logistique sur
   `U_k(x) - U_k(y)`, optimisation par gradient avec recuit de la température. Plus robuste aux minima locaux, un peu
   moins interprétable. Bon candidat de comparaison pour le rapport.
2. **MIP sur un sous-échantillon, puis extension.** Résoudre le MIP sur quelques centaines de paires, puis réaffecter le
   reste. Simple mais dépend fortement du sous-échantillon.

## Cas des voitures

1. Utiliser `load_cars_pairs(include_categorical=True)` : sans type et fuel, 20 % des paires sont inexplicables.
2. Pour les critères nominaux, ne pas imposer la monotonie : une valeur libre par modalité (une modalité sert de
   référence à 0).
3. Séparer apprentissage et test **par choix** (`meta["choice_id"]`).
4. Pas de vérité terrain : choisir K par le gain de paires expliquées sur le test, puis interpréter chaque cluster avec
   les attributs clients (`meta["customer"]`) et ses critères dominants (poids = somme des `delta` du critère).

## Protocole de validation

1. dataset_4 et dataset_10 : PairsExplained et ClusterIntersection (via `evaluation.py`), plus temps de calcul.
2. Comparer plusieurs K (2, 3, 4) et plusieurs L (3, 5, 8), toujours à K égal pour les comparaisons.
3. Contrôler la stabilité : même résultat avec d'autres graines.
4. Comparer au MIP sur dataset_4 (qualité contre temps) : c'est l'argument central du rapport.

## Étapes proposées

1. Fonction `fit_cluster_lp(X, Y, L, epsilon)` + test sur un seul cluster de dataset_4 (Z connu).
2. Boucle d'alternance et initialisation sur dataset_4.
3. `predict_utility` conforme (forme `(n_samples, K)`, utilités sur la même échelle).
4. Passage à dataset_10 et mesure du temps.
5. Voitures, interprétation, figures.
6. Nettoyage, docstrings, rédaction de la partie heuristique du rapport.
