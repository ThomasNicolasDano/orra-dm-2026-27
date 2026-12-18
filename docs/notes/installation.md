# Guide d'installation sous Windows

Testé le 18 décembre 2026 sur Windows 11. Ce guide est autonome : en le suivant dans l'ordre, vous obtenez un poste
prêt à travailler, sans rien demander à personne.

**Durée** : environ 30 minutes, dont le téléchargement de TensorFlow, qui est long.

Le fichier `config/env.yml` du prof est un export macOS : il ne s'installe pas sous Windows. On utilise donc
`config/env_windows.yml`, décrit plus bas.

## 0. Avant de commencer

### Logiciels à installer

1. **Git for Windows** : https://git-scm.com/download/win (laisser les options par défaut, Git LFS est inclus).
2. **Anaconda** ou **Miniconda** : https://www.anaconda.com/download (ou Miniconda, plus léger).

Pour vérifier, ouvrir l'**Anaconda Prompt** (menu Démarrer, taper « Anaconda Prompt ») et taper :

```bash
git --version
git lfs version
conda --version
```

Les trois doivent afficher un numéro de version.

### Quel terminal utiliser

**Toutes les commandes de ce guide sont à taper dans l'Anaconda Prompt.** Ni PowerShell ni Git Bash : certaines
commandes (variables comme `%USERPROFILE%`, `conda activate`) n'y fonctionnent pas de la même façon.

### Accès au dépôt GitHub

Le dépôt appartient à **ThomasNicolasDano**. Il est public : tout le monde peut le **lire** et le cloner. Pour y
**pousser** son travail, il faut être ajouté comme collaborateur : demander à Thomas (GitHub, Settings du dépôt,
Collaborators, Add people), puis accepter l'invitation reçue par e-mail. Il faut aussi un compte GitHub.

## 1. Cloner le dépôt

Choisir un dossier de travail **sans espace dans son chemin** et **hors OneDrive** (par exemple `C:\Projets`).

```bash
cd C:\Projets
git lfs install
git clone https://github.com/ThomasNicolasDano/orra-dm-2026-27.git
cd orra-dm-2026-27
git lfs pull
```

**Vérification** : le fichier `data\dataset_10\X.npy` doit faire environ 3 Mo. S'il fait quelques octets, Git LFS
n'a pas téléchargé les données : relancer `git lfs pull`.

**Si `config\env_windows.yml` est absent** (il peut ne pas être encore dans la branche principale), le récupérer avec :

```bash
git checkout heuristique
```

## 2. Créer l'environnement Python

```bash
conda env create -f config/env_windows.yml
conda activate cs_td
```

Cela installe Python 3.12, numpy, scipy, pandas, matplotlib, gurobipy 13 et choice-learn (qui tire TensorFlow :
plusieurs centaines de Mo). Si conda propose d'accepter des conditions d'utilisation, accepter.

## 3. Licence académique Gurobi

Sans licence, Gurobi est limité à 2000 variables et 2000 contraintes : insuffisant pour nos jeux de données
(dataset_4 en demande déjà plus). **Chaque personne doit obtenir sa propre licence**, liée à son ordinateur.
Ne partagez jamais votre clé ni votre fichier `gurobi.lic`, ni en message, ni sur GitHub, ni en capture d'écran.

1. Aller sur https://portal.gurobi.com et créer un compte avec l'**adresse e-mail de l'école**
   (l'adresse universitaire est obligatoire pour une licence académique). Confirmer l'e-mail.
2. Dans le portail, ouvrir la section des licences et demander une licence **« Named-User Academic »**.
   On obtient une clé de la forme `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`.
3. Activer la clé. Le paquet `gurobipy` installé par pip ne contient pas l'outil d'activation `grbgetkey` : on le prend
   dans un petit environnement temporaire.

   **Il faut être connecté au réseau de l'école ou à son VPN pendant cette étape** : Gurobi vérifie que vous êtes étudiant.

   ```bash
   conda create -n grb_tools -c gurobi gurobi
   conda activate grb_tools
   grbgetkey --path "%USERPROFILE%" VOTRE-CLE
   conda activate cs_td
   ```

   En fin d'activation, le message indique que le fichier `gurobi.lic` est écrit dans votre dossier utilisateur
   (`C:\Users\VOTRE_NOM`). `gurobipy` le retrouve tout seul, sans configuration.
4. Optionnel : supprimer l'environnement temporaire avec `conda env remove -n grb_tools`.

**Piège connu** : si Python répond `Version number is 14.0, license is for version 13.0`, la version de `gurobipy` ne
correspond pas à la licence. Corriger avec :

```bash
pip install --force-reinstall --no-deps "gurobipy~=13.0"
```

Écrire `~=13.0` et pas `<14` : sous Windows, `<` et `>` sont pris pour des redirections et créent un fichier parasite.

**Test de la licence** : cette commande doit afficher `Academic license - for non-commercial use only` et ne pas
signaler de limite de taille.

```bash
python -c "import gurobipy as gp; gp.Model()"
```

## 4. Récupérer les PDF

Les PDF du cours ne sont **pas** dans le dépôt (il est public, les supports du prof ne doivent pas y être). Chacun les
copie à la main, ils sont ignorés par git :

1. `docs\cours\Projet_ORRA_2026_27.pdf` : le sujet du projet (fourni par les profs, demander une copie à Maxime si besoin).
2. `docs\papiers\Jacquet-Lagreze_Siskos_EJOR_1982.pdf` : l'article de la méthode UTA.

Leurs résumés sont dans `docs\notes\synthese_documents.md`, on peut commencer par là.

## 5. Test de bout en bout

```bash
python python/cars_data.py
```

Doit afficher `pairs: (23270, 9) | choices: 4654 ...` puis `OK`.

```bash
python evaluation.py data
```

Ne marchera qu'une fois les modèles écrits : tant que `TwoClustersMIP` et `HeuristicModel` sont des squelettes, le
script s'arrête sur une erreur (`predict_utility` renvoie `None`). C'est normal, ce n'est pas votre installation.

## 6. Créer sa branche de travail

Une branche par personne (voir `docs/notes/organisation.md`) : `heuristique`, `mip` ou `evaluation`. Pour créer la sienne
à partir de la branche principale à jour (exemple avec `mip`) :

```bash
git checkout master
git pull
git checkout -b mip
git push -u origin mip
```

Ensuite, au quotidien : `git pull` avant de travailler, puis `git add`, `git commit -m "message clair"` et `git push`
à la fin. La branche `heuristique` existe déjà : celui qui la prend fait seulement `git checkout heuristique`.

## 7. Problèmes fréquents

| Symptôme | Cause et solution |
|---|---|
| `ModuleNotFoundError: gurobipy` | L'environnement n'est pas activé : `conda activate cs_td` |
| `Version number is 14.0, license is for version 13.0` | Voir le piège de l'étape 3 |
| `Model too large for size-limited license` | La licence académique n'est pas installée : refaire l'étape 3 |
| `grbgetkey` échoue ou ne répond pas | Vous n'êtes pas sur le réseau ou le VPN de l'école |
| Les fichiers `.npy` font quelques octets | `git lfs install` puis `git lfs pull` |
| Un fichier nommé `13` ou `=13` apparaît dans le dossier | Une commande pip contenait `<` ou `>` : supprimer ce fichier |
| `conda run` renvoie une sortie vide | Activer l'environnement avec `conda activate` plutôt que d'utiliser `conda run` |
