# Installation sous Windows (testée le 18 décembre 2026)

Pour reproduire l'environnement de Maxime. Le fichier `config/env.yml` du prof est un export macOS : il ne s'installe pas
sous Windows. On utilise `config/env_windows.yml`.

## 1. Cloner le dépôt

À faire dans le dossier de votre choix, de préférence **sans espace dans le chemin** et **hors OneDrive**.

```bash
git lfs install
git clone https://github.com/ThomasNicolasDano/orra-dm-2026-27.git
cd orra-dm-2026-27
git lfs pull
```

Vérification : `data/dataset_10/X.npy` doit faire environ 3 Mo (si c'est quelques octets, LFS n'a pas téléchargé les données).

## 2. Créer l'environnement Python

```bash
conda env create -f config/env_windows.yml
conda activate cs_td
```

Cela installe Python 3.12, numpy, scipy, pandas, matplotlib, gurobipy 13 et choice-learn (qui tire TensorFlow : le
téléchargement est long, plusieurs centaines de Mo).

## 3. Licence académique Gurobi

La version d'essai (installée par pip) est limitée à 2000 variables et 2000 contraintes : insuffisant pour nos jeux de
données. Chaque personne doit obtenir **sa propre** licence, liée à son ordinateur.

1. Créer un compte sur le portail Gurobi avec l'**adresse e-mail de l'école**, puis demander une licence
   « Named-User Academic ». On obtient une clé de la forme `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`.
2. `pip install gurobipy` n'installe pas l'outil d'activation `grbgetkey`. Le plus simple sans installer Gurobi en entier :
   un petit environnement conda temporaire.

   ```bash
   conda create -n grb_tools -c gurobi gurobi
   conda activate grb_tools
   grbgetkey --path "%USERPROFILE%" VOTRE-CLE
   ```

   Il faut être sur le **réseau de l'école ou son VPN** pendant cette étape. Le fichier `gurobi.lic` est écrit dans le
   dossier utilisateur, et `gurobipy` le retrouve tout seul. L'environnement `grb_tools` peut ensuite être supprimé.
3. Ne jamais publier la clé ni `gurobi.lic` (pas de commit, pas de capture d'écran).

**Piège rencontré** : si Python répond `Version number is 14.0, license is for version 13.0`, la version de `gurobipy` ne
correspond pas à la licence. Corriger avec `pip install --force-reinstall --no-deps "gurobipy~=13.0"`. Évitez
`conda run` et les symboles `<` et `>` dans les commandes `pip` sous Windows : `cmd` les prend pour des redirections.

## 4. Test de bout en bout

```bash
python python/cars_data.py
python evaluation.py data
```

Le premier doit afficher `OK`. Le second ne marchera qu'une fois les modèles écrits : tant que `TwoClustersMIP` et
`HeuristicModel` sont des squelettes, il s'arrête sur une erreur (`predict_utility` renvoie `None`), c'est normal.

## 5. Les PDF

Ils ne sont pas dans le dépôt. Les copier à la main :

1. `docs/cours/Projet_ORRA_2026_27.pdf` (le sujet)
2. `docs/papiers/Jacquet-Lagreze_Siskos_EJOR_1982.pdf` (l'article UTA)

Git les ignore automatiquement.
