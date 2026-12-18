# Slides du cours (Decision Aid, V. Mousseau)

Les sept cours en PDF annotés « So What » sont copiés **en local** dans `docs/cours/slides/`, avec leur texte extrait dans
`docs/cours/slides/texte/` (un fichier `.txt` par cours, une section `=== page N ===` par slide). Ces fichiers sont ignorés
par git : ils ne sont pas sur GitHub et un clone neuf ne les contient pas. Chacun récupère les slides auprès des profs.

Copie du 18 décembre 2026. Elle ne suit pas le dossier d'origine : pour la rafraîchir, relancer le script local
`docs/cours/sync_slides.ps1` (lui aussi ignoré par git).

## Quel cours consulter, et quand

| Cours | Slides | Utilité pour le projet |
|---|---|---|
| S2, Synthesis criterion, MAVT, UTA | 25 | **Indispensable.** Formulation du programme linéaire UTA, base du MIP et de l'heuristique |
| S1, Preference modelling | 43 | Utile. Relation de préférence, représentation par une fonction (théorème de Cantor) |
| S2, Multicriteria decision | 50 | Utile. Dominance, et pourquoi une somme pondérée ne suffit pas (critères qui interagissent) |
| S1, Basic concepts | 59 | Culture générale : les trois problématiques (choix, rangement, tri) |
| S3, Pairwise comparison (surclassement) | 65 | Peu utile ici (ELECTRE). Au mieux une comparaison dans le rapport |
| S6, Utility theory | 75 | Peu utile ici (décision dans l'incertain, von Neumann Morgenstern) |
| S8, Decision trees | 31 | Hors sujet pour ce projet |

## Ce qu'il faut retenir du cours UTA (S2, slides 17 à 25)

1. **Modèle** : `v(x) = somme sur i de v_i(x_i)`, chaque `v_i` affine par morceaux et croissante. L'échelle `[min_i, max_i]`
   est coupée en `L` intervalles égaux, points de cassure `x_i^k = min_i + k (max_i - min_i) / L`.
2. **Astuce de la slide 21** : le poids du critère est absorbé dans sa fonction marginale. On impose `v_i(x_i^0) = 0` et
   `somme des v_i(x_i^L) = 1`, et la hauteur finale de `v_i` joue le rôle du poids. Le modèle devient **linéaire** dans
   ses variables, qui sont les valeurs `v_i(x_i^l)`.
3. **Erreurs** : `v'(x) = v(x) - sigma_plus(x) + sigma_moins(x)` avec `sigma >= 0` (sur et sous estimation). On minimise
   la somme des erreurs.
4. **Programme linéaire (slide 25)** : pour `x` préféré à `y`, `v(x) + sigma_moins(x) - sigma_plus(x) >= v(y) + sigma_moins(y) - sigma_plus(y) + epsilon`.
   Monotonie `v_i(x_i^{l+1}) - v_i(x_i^l) >= 0`, normalisation `v_i(x_i^0) = 0` et `somme des v_i(x_i^L) = 1`.
5. **Deux coquilles dans la slide 25** (signalées dans l'annotation même) : la monotonie est écrite à l'envers, et
   l'inégalité stricte `>` doit être lue `>= epsilon`. À ne pas recopier telles quelles dans le code ni dans le rapport.

## Liens avec notre projet

1. **Notations.** Les slides écrivent `v_i(x_i^l)` avec des erreurs par alternative. Le sujet impose `u_i^k(x_i^l)` avec
   un indice de cluster `k`. Dans le rapport, suivre le sujet.
2. **Erreurs par alternative ou par paire.** La slide suppose un classement d'alternatives, une erreur par alternative.
   Nos données sont des paires indépendantes : il faut une erreur par paire, c'est la variante PL3 de l'article de 1982.
3. **Epsilon.** La slide l'utilise comme marge minimale de préférence stricte, c'est le `epsilon` que le sujet demande
   d'étudier. Un epsilon trop petit autorise des utilités quasi égales qui « expliquent » les paires pour rien.
4. **Normalisation.** L'exemple de Thierry (slides 7 à 10) montre qu'une normalisation qui dépend de l'ensemble des
   alternatives change le classement (rank reversal). Notre chargeur voitures normalise sur tout le jeu de données et pas
   par paire ou par sous ensemble : c'est conforme, à garder tel quel.
5. **Poids et unités.** Un poids n'a de sens qu'avec l'unité de son critère (slide 11). Raison de plus pour des critères
   tous mis dans [0, 1], comme dans nos données.
6. **Limite d'une somme pondérée** (cours S2 Multicriteria, slide 46) : des critères qui interagissent la rendent
   incompatible avec certaines préférences. C'est l'argument pour des fonctions marginales non linéaires (L pièces).
