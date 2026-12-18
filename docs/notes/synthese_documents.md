# Synthèse des documents de référence

Résumés écrits par nous. Les PDF originaux restent hors de git (voir `docs/README.md`).

## 1. Sujet du projet (`cours/Projet_ORRA_2026_27.pdf`)

### Contexte
Un distributeur veut comprendre la diversité de ses clients à partir de leurs choix passés. Deux objectifs :
regrouper les clients qui décident de façon similaire, et apprendre pour chaque groupe une fonction de décision
qui classe les alternatives.

### Notations imposées (à reprendre telles quelles dans le rapport et le code)
- `K` clusters, indice `k`
- `n` critères, indice `i`
- `L` morceaux linéaires par fonction marginale, indice `l`. L'échelle du critère `i` est coupée en `L` intervalles de bornes `x_i^0 < x_i^1 < ... < x_i^L`
- `P` paires apprises, indice `j` : `x^(j) ≽ y^(j)`
- Valeurs aux points de cassure : `u_i^k(x_i^l)`
- Fonction de décision du cluster `k` : `u_k(x) = Σ_i u_i^k(x_i)`

### Ce qu'on doit obtenir
- Pour chaque cluster : `u_k(x) > u_k(y) + ε` si et seulement si `x ≽_k y`
- Chaque paire `j` est expliquée par au moins un cluster

### Les trois étapes
1. **Formuler le MIP** : variables, contraintes, objectif, avec les notations ci-dessus. Le premier TD peut servir d'appui.
2. **L'implémenter** dans `TwoClustersMIP` et le résoudre sur `dataset_4` (P = 400, K = 2, L = 5, n = 4).
   Comparer les résultats pour plusieurs valeurs de `ε`, les interpréter et recommander une valeur finale.
3. **Passer à l'échelle** : le MIP ne tient pas sur de gros volumes. Proposer une méthode rapide dans
   `HeuristicModel`, l'appliquer au jeu de données voitures (choix parmi 6 voitures, clients et voitures décrits
   par des caractéristiques) et analyser les résultats. Méthode libre, mais une solution interprétable est appréciée.

### Organisation et rendu
- Séances : 18 décembre et 18 janvier (8h15 à 11h30). Groupes de 3, inscription sur Edunao.
- Oral + rapport (démarche, résultats, y compris les pistes qui n'ont pas marché) + code propre et documenté.
- Le MIP doit être écrit clairement dans le rapport (variables, contraintes, objectif).
- Toute librairie ajoutée va dans `config/env.yml`.
- `evaluation.py` sera relancé sur un **nouveau** jeu de données du même format que `dataset_4`.

### Métriques
- **Paires expliquées** : part des paires pour lesquelles au moins un cluster donne `u_k(x) ≥ u_k(y)`.
- **Intersection de clusters** : part des paires attribuées au bon cluster.
- On peut proposer d'autres métriques et des visualisations, c'est encouragé.

### Outils conseillés
Gurobi (licence académique) ou OR-Tools.

## 2. Méthode UTA (`papiers/Jacquet-Lagreze_Siskos_EJOR_1982.pdf`)

Jacquet-Lagrèze et Siskos, *Assessing a set of additive utility functions for multicriteria decision-making, the UTA method*, EJOR 10 (1982) 151-164.

### Idée
Régression ordinale : à partir d'un classement donné par le décideur et des évaluations multicritères des
actions, on estime par programmation linéaire une utilité additive `U(g) = Σ_i u_i(g_i)` cohérente avec ce classement.

### Points clés pour notre MIP
- **Fonctions marginales linéaires par morceaux** : l'intervalle `[g_i_min, g_i_max]` de chaque critère est coupé
  en morceaux de même longueur. Les inconnues sont les valeurs de `u_i` aux points de cassure, et la valeur d'une
  action entre deux points est obtenue par interpolation linéaire. C'est ce qui rend le modèle linéaire en ses variables.
- **Monotonie** : `u_i(g_i^{l+1}) - u_i(g_i^l) ≥ s_i` (souvent `s_i = 0`), car plus un critère est élevé, plus il est apprécié.
- **Normalisation** : `u_i(g_i_min) = 0` pour tout `i`, et `Σ_i u_i(g_i_max) = 1`.
- **Erreurs** : on ajoute à chaque action une variable d'erreur positive `σ(a)`, et une préférence stricte `a P b`
  s'écrit `U(a) - U(b) + σ(a) - σ(b) ≥ δ`. L'objectif minimise la somme des erreurs (éventuellement pondérées).
  Le `δ` de l'article joue le rôle du `ε` du sujet.
- **Paires non transitives** (section 4.1, PL3) : au lieu d'une erreur par action, une erreur par paire `z_ab`.
  C'est la forme qui colle à nos données (des paires indépendantes, pas un classement global).
- **Compter les paires violées** (PL4) : avec des variables binaires 0/1 par paire, on peut minimiser le nombre
  de paires mal classées (lien avec le tau de Kendall). C'est exactement le genre de binaires qu'il faudra
  pour décider quel cluster explique quelle paire.
- **Post-optimalité** : plusieurs fonctions d'utilité peuvent être aussi bonnes. L'article explore ce polyèdre
  de solutions quasi optimales pour mesurer la robustesse. Piste possible pour la discussion du rapport.
