"""Generate the five detailed guides: 00 in docs/guide/, the others in the folder of their part.

Requires reportlab and the Segoe UI fonts (Windows). Shared layout lives in guide_kit.py.
Usage: python docs/guide/build_guides.py [path to a folder containing reportlab]
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])

from reportlab.graphics.shapes import Drawing, Line, PolyLine, String, Rect  # noqa: E402

from reportlab.platypus import Paragraph  # noqa: E402

from guide_kit import *  # noqa: E402,F401,F403

DATE = "version du 18 décembre 2026"
REPERE = ("Repères indicatifs mesurés sur des prototypes jetables (une graine, pas de réglage). "
          "À refaire avec le vrai code : ils servent à calibrer les attentes, pas à les citer dans le rapport.")


# Each role guide sits in the folder of its part; 00 stays in docs/guide/.
ROOT = os.path.dirname(os.path.dirname(HERE))
PLACES = {"01_MIP.pdf": ("1_mip", "Guide_MIP.pdf"),
          "02_Heuristique.pdf": ("2_heuristique", "Guide_heuristique.pdf"),
          "03_Evaluation.pdf": ("3_evaluation", "Guide_evaluation.pdf"),
          "04_Rapport_et_oral.pdf": ("4_rapport_et_oral", "Guide_rapport_et_oral.pdf")}


def out(name):
    if name in PLACES:
        return os.path.join(ROOT, *PLACES[name])
    return os.path.join(HERE, name)


def tidy(story):
    """Keep each section heading with what follows (4 blocks; 6 for the 'Repères' and 'Piloter' sections)."""
    res, i = [], 0
    while i < len(story):
        f = story[i]
        is_h = isinstance(f, Paragraph) and f.style.name == "h1" and i + 2 < len(story)
        if is_h:
            txt = f.getPlainText()
            n = 6 if txt.startswith(("Repères", "Piloter")) else 4
            grp = []
            for g in story[i:i + n]:
                grp += list(g._content) if isinstance(g, KeepTogether) else [g]
            res.append(KeepTogether(grp))
            i += n
        else:
            res.append(f)
            i += 1
    return res


_make_pdf = make_pdf


def make_pdf(path, story, footer, title):  # noqa: F811
    _make_pdf(path, tidy(story), footer, title)


def ia_section(color, context, checks):
    """'Piloter l'IA' : prompt template + review checklist."""
    s = h1("Piloter l'IA sur cette partie", color)
    s.append(P("Une IA code vite mais ne connaît ni nos conventions ni le piège du sujet. Donnez-lui un cadre précis, "
               "puis relisez avec la liste ci-dessous. <b>Vous restez responsable de chaque ligne rendue.</b>"))
    s.append(Spacer(1, 4))
    s.append(P("MODÈLE DE PROMPT", LABEL))
    s.append(code_box(context))
    s.append(P("À VÉRIFIER SYSTÉMATIQUEMENT DANS CE QU'ELLE RENVOIE", LABEL))
    s += bullets(checks, color=color)
    return s


# =====================================================================
# 00 Comprendre le sujet
# =====================================================================
def marginal_figure():
    d = Drawing(W, 120)
    x0, y0, pw, ph = 40, 22, 190, 86
    d.add(Rect(x0, y0, pw, ph, strokeColor=LINE, fillColor=PAPER, strokeWidth=0.6))
    pts = [0.0, 0.10, 0.18, 0.40, 0.46, 0.50]  # cumulated utility at l/5
    L = 5
    path = []
    for l in range(L + 1):
        x = x0 + pw * l / L
        y = y0 + ph * pts[l] / 0.5
        path += [x, y]
        d.add(Line(x, y0, x, y0 - 3, strokeColor=MUTED, strokeWidth=0.6))
        d.add(String(x, y0 - 12, f"{l}/{L}" if l not in (0, L) else ("0" if l == 0 else "1"), fontName="Seg", fontSize=7.5,
                     fillColor=MUTED, textAnchor="middle"))
    d.add(PolyLine(path, strokeColor=C_MIP, strokeWidth=1.8))
    for i in range(0, len(path), 2):
        d.add(Rect(path[i] - 2, path[i + 1] - 2, 4, 4, fillColor=C_MIP, strokeColor=C_MIP))
    d.add(String(x0 + pw / 2, y0 - 21, "valeur du critère i (normalisée dans [0, 1])", fontName="Seg", fontSize=7.8,
                 fillColor=MUTED, textAnchor="middle"))
    d.add(String(x0 - 6, y0 + ph / 2, "u", fontName="Seg-I", fontSize=9, fillColor=NAVY, textAnchor="end"))
    # delta annotation
    d.add(String(x0 + pw * 0.5 + 6, y0 + ph * 0.5 - 14, "δ", fontName="Seg-I", fontSize=9, fillColor=C_HEU))
    d.add(Line(x0 + pw * 0.4, y0 + ph * 0.36, x0 + pw * 0.6, y0 + ph * 0.36, strokeColor=C_HEU, strokeWidth=0.7))
    d.add(Line(x0 + pw * 0.6, y0 + ph * 0.36, x0 + pw * 0.6, y0 + ph * 0.8, strokeColor=C_HEU, strokeWidth=0.7))
    right = x0 + pw + 20
    lines = [("Une fonction marginale u<sub>i</sub><super>k</super> est une ligne brisée croissante.", 0),
             ("Elle est fixée par ses L valeurs aux points l/L : ce sont les inconnues.", 1),
             ("Chaque marche δ (en orange) est un incrément positif : la monotonie vient gratuitement.", 2)]
    return d, right, lines


def build_00():
    s = [banner("Comprendre le sujet", "Ce qu'on modélise, ce qu'on cherche, comment on est noté",
                f"Projet ORRA · Decision Making 2026-27 · {DATE}", TEAL), Spacer(1, 6)]

    s += h1("1. En une phrase")
    s.append(P("On observe des <b>choix par paires</b> (le décideur a préféré x à y) venant de <b>plusieurs groupes de décideurs "
               "cachés</b>. On doit retrouver les groupes <b>et</b> pour chacun une fonction de score simple (somme de "
               "fonctions critère par critère) qui reproduit ses choix."))
    s.append(Spacer(1, 4))
    s.append(box([P("Entrée : pour chaque paire j, deux vecteurs de n critères, <b>X[j]</b> (préféré) et <b>Y[j]</b>. Aucune "
                    "étiquette de groupe.<br/>"
                    "Sortie : une utilité u<sub>k</sub> pour chacun des K groupes. Une paire est <b>expliquée</b> si au moins "
                    "un groupe donne à X[j] une utilité supérieure à celle de Y[j] d'au moins ε.", CELL)]))

    s += h1("2. Le modèle exact")
    s.append(P("<b>Utilité du groupe k.</b> Somme sur les critères, chaque terme ne dépend que de son critère :"))
    s.append(Spacer(1, 2))
    s.append(box([P("u<sub>k</sub>(x) = Σ<sub>i=1..n</sub> u<sub>i</sub><super>k</super>(x<sub>i</sub>)", FORMULA)], pad=5))
    s.append(Spacer(1, 4))
    s.append(P("<b>Fonction marginale.</b> Chaque critère est coupé en L intervalles égaux (points x<sub>i</sub><super>l</super> = l/L). "
               "Entre deux points la fonction est une droite. On pose "
               "u<sub>i</sub><super>k</super>(x<sub>i</sub><super>l</super>) = Σ<sub>m≤l</sub> δ<sub>i,m</sub><super>k</super> avec "
               "<b>δ ≥ 0</b> : u<sub>i</sub><super>k</super>(0) = 0, la fonction est croissante, et la somme de tous les δ d'un "
               "cluster vaut 1."))
    d, rx, lines = marginal_figure()
    txt = [P(t, style("fg", fontSize=8.6, leading=11.6)) for t, _ in lines]
    fig = Table([[d, txt]], colWidths=[W * 0.58, W * 0.42])
    fig.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    s.append(fig)
    s.append(Spacer(1, 3))
    s.append(data_table(
        ["Symbole", "Sens", "Valeur ou statut"],
        [["K", "nombre de clusters", "donné (2 sur dataset_4, 3 sur dataset_10)"],
         ["n", "nombre de critères", "lu dans les données"],
         ["L", "nombre de pièces par critère", "donné à la construction (5 dans evaluation.py), à nous de le gérer"],
         ["P", "nombre de paires", "lu dans les données"],
         ["δ<sub>i,l</sub><super>k</super>", "gain d'utilité du critère i sur la pièce l, cluster k", "<b>inconnue</b> (K · n · L valeurs ≥ 0)"],
         ["ε", "marge minimale pour dire « strictement préféré »", "<b>paramètre à étudier</b> et à recommander"]],
        [24 * mm, 66 * mm, W - 90 * mm]))
    s.append(Spacer(1, 4))
    s.append(callout("Pourquoi cette écriture avec δ", [P(
        "Elle contient déjà trois exigences du modèle UTA : fonction croissante, nulle au pire niveau, utilité totale "
        "bornée par 1. Résultat : <b>les K utilités sont sur la même échelle</b> et on pourra les comparer entre clusters. "
        "Le poids d'un critère est simplement u<sub>i</sub>(1).", CELL)], TEAL))

    s += h1("3. Ce qu'il faut trouver, et pourquoi c'est difficile")
    s += bullets([
        "<b>Les δ de chaque cluster</b> : si on connaissait les groupes, ce serait un simple programme linéaire par groupe.",
        "<b>L'appartenance de chaque paire à un groupe</b> : si on connaissait les utilités, il suffirait de choisir le groupe qui "
        "explique le mieux la paire.",
        "Chacun des deux problèmes est facile <b>à l'autre connu</b>. Ensemble ils forment un problème combinatoire (K<super>P</super> "
        "affectations possibles) : le MIP le résout exactement mais lentement, l'heuristique alterne les deux sous-problèmes.",
        "Les clusters sont <b>sans nom</b> : échanger les étiquettes 1 et 2 donne la même solution. Les métriques en tiennent compte.",
    ])

    s += h1("4. Les trois livrables et la notation")
    s.append(data_table(
        ["Livrable", "Ce que les profs regardent"],
        [["TwoClustersMIP (dataset_4)", "Lancé par <b>python evaluation.py data</b> sur un jeu NOUVEAU de même format, K = 2, L = 5. "
                                       "Aucune limite de temps dans le script : c'est à <i>fit</i> de s'en donner une."],
         ["HeuristicModel (dataset_10, voitures)", "K = 3, apprentissage sur 80 %, test sur 20 %. Valeur attendue : passer à l'échelle."],
         ["Rapport et oral", "Variables, contraintes et objectif du MIP posés proprement avec les notations du sujet, démarche, "
                             "étude de ε avec une valeur recommandée, comparaison MIP et heuristique, pistes abandonnées."]],
        [48 * mm, W - 48 * mm]))
    s.append(Spacer(1, 4))
    s.append(P("<b>Deux métriques dans evaluation.py</b> (python/metrics.py) :"))
    s += bullets([
        "<b>PairsExplained (pe)</b> : part des paires pour lesquelles <i>au moins un</i> cluster a U(x) − U(y) &gt; 0. Elle "
        "augmente mécaniquement avec K : ne comparer des pe qu'à K égal.",
        "<b>ClusterIntersection (ci)</b> : indice de Rand entre clusters prédits et vrais. Indépendant de l'ordre des étiquettes. "
        "Le hasard donne environ 0,5 pour K = 2 et 0,56 pour K = 3 : un ci proche de ces valeurs veut dire « clusters non retrouvés ».",
        "La prédiction du cluster d'une paire est l'argmax sur k de U<sub>k</sub>(x) − U<sub>k</sub>(y) : d'où l'importance d'utilités "
        "<b>à la même échelle</b> pour tous les clusters.",
    ])
    s.append(P("Z, la vraie étiquette de cluster, est <b>interdit pour l'apprentissage</b> : il ne sert qu'à vérifier.", SMALL))

    s += h1("5. Les données")
    s.append(data_table(
        ["Jeu", "Paires", "Critères", "K", "Remarques"],
        [["dataset_4", "2000", "4", "2", "1000 par cluster. Le sujet annonce 400 paires : il y en a 2000, donc 4000 binaires"],
         ["dataset_10", "40 002", "10", "3", "13 334 par cluster. Train 80 %, test 20 % (graine 123)"],
         ["Voitures", "23 270", "9 numériques + type (6 niveaux) + carburant (4)", "à choisir",
          "4654 choix parmi 6 voitures, donc 5 paires par choix. Attributs clients : college, hsg2, coml5. Pas de Z"]],
        [24 * mm, 17 * mm, 38 * mm, 15 * mm, W - 94 * mm]))
    s.append(Spacer(1, 3))
    s.append(callout("Piège des voitures", [P(
        "Les 6 alternatives vont par <b>jumelles</b> (1 avec 2, 3 avec 4, 5 avec 6) qui ont les mêmes critères numériques. Quand le "
        "client choisit l'une contre sa jumelle, X = Y sur les 9 critères numériques : <b>20 % des paires (4654)</b> sont "
        "inexplicables sans type et carburant, donc un plafond de pe à 80 %. Autre point : certains critères sont « moins c'est mieux » "
        "(prix, accélération, pollution, coût). <i>python/cars_data.py</i> les inverse : c'est notre lecture des données, à valider.", CELL)],
        WARN, WARN_BG))

    s += h1("6. Pièges de lecture du sujet et du cours")
    s += bullets([
        "La diapo UTA du cours (S2, diapo 25) contient deux coquilles : monotonie inversée et « &gt; » à la place de « ≥ ε ». Se fier "
        "à la formulation de ce guide et du sujet.",
        "Exemple du cours sur l'inversion de rang : une normalisation qui dépend de l'ensemble des alternatives est dangereuse. Ici la "
        "normalisation (somme des δ = 1) ne dépend que du modèle.",
        "ε trop petit (proche des tolérances de Gurobi, 1e-5 et 1e-6) donne des solutions « explicatives » qui ne le sont pas vraiment. "
        "ε trop grand rend des paires inexplicables. Le sujet veut une étude et une valeur recommandée.",
        "L'objectif du MIP est de <b>minimiser le nombre de paires non expliquées</b>, pas de maximiser des marges.",
    ])
    make_pdf(out("00_Comprendre_le_sujet.pdf"), s, "Projet ORRA · 00 Comprendre le sujet", "00 Comprendre le sujet")


# =====================================================================
# 01 MIP
# =====================================================================
def build_01():
    c = C_MIP
    s = [banner("Rôle 1 : le MIP", "TwoClustersMIP : clustering et UTA résolus en une seule optimisation",
                f"Branche mip · python/models.py · test sur dataset_4 · {DATE}", c), Spacer(1, 6)]

    s += h1("Objectif de la partie", c)
    s.append(P("Écrire, coder et valider un <b>programme linéaire en nombres entiers</b> qui, d'un seul coup, affecte chaque paire à un "
               "cluster et fixe les utilités de chaque cluster, de façon à <b>expliquer le plus de paires possible</b>. "
               "C'est la référence exacte : même si lent, il dit ce qui est atteignable, et sert d'étalon à l'heuristique."))
    s.append(Spacer(1, 3))
    s.append(callout("Ce que vous devez savoir expliquer à l'oral", [P(
        "Chaque variable, chaque contrainte et l'objectif, <b>en langage courant</b> : à quoi sert-elle, que se passerait-il si on la "
        "retirait ? Le rapport doit les écrire avec les notations du sujet.", CELL)], c))

    s += h1("La formulation, et le rôle de chaque morceau", c)
    s.append(data_table(
        ["Élément", "Écriture", "Rôle"],
        [["Variables δ", "δ<sub>i,l</sub><super>k</super> ≥ 0", "Les utilités : u<sub>i</sub><super>k</super>(x<sub>i</sub><super>l</super>) = Σ<sub>m≤l</sub> δ<sub>i,m</sub><super>k</super>"],
         ["Affectation", "z<sub>jk</sub> binaire", "z<sub>jk</sub> = 1 si on décide que la paire j est expliquée par le cluster k"],
         ["Erreur", "e<sub>j</sub> binaire", "e<sub>j</sub> = 1 si la paire j n'est expliquée par aucun cluster (on l'accepte comme erreur)"],
         ["C1 Normalisation", "Σ<sub>i,l</sub> δ<sub>i,l</sub><super>k</super> = 1 pour chaque k", "Utilité entre 0 et 1, échelle commune aux clusters, évite la solution triviale « tout à zéro »"],
         ["C2 Explication", "D<sub>j</sub> · δ<super>k</super> ≥ ε − M(1 − z<sub>jk</sub>)", "Si z<sub>jk</sub> = 1, l'utilité de X[j] dépasse celle de Y[j] d'au moins ε. Si z<sub>jk</sub> = 0, la contrainte est neutralisée par M"],
         ["C3 Couverture", "Σ<sub>k</sub> z<sub>jk</sub> + e<sub>j</sub> ≥ 1", "Chaque paire est soit affectée à un cluster, soit déclarée en erreur"],
         ["Objectif", "min Σ<sub>j</sub> e<sub>j</sub>", "Maximiser le nombre de paires expliquées"]],
        [27 * mm, 54 * mm, W - 81 * mm]))
    s.append(Spacer(1, 3))
    s.append(P("Ici D<sub>j</sub> est le vecteur « profil de x<sub>j</sub> moins profil de y<sub>j</sub> » dans la base des pièces : pour la pièce l du "
               "critère i, la part de la pièce parcourue par x moins celle parcourue par y. Le produit D<sub>j</sub> · δ<super>k</super> "
               "est exactement u<sub>k</sub>(x<sub>j</sub>) − u<sub>k</sub>(y<sub>j</sub>) : <b>tout est linéaire</b>, seules les affectations sont entières.", SMALL))
    s.append(Spacer(1, 3))
    s.append(callout("Pourquoi M = 1 + ε suffit", [P(
        "Grâce à C1, l'utilité totale est dans [0, 1], donc la différence est dans [−1, 1]. Il suffit que M compense le pire cas "
        "(ε − (−1) = 1 + ε). Un M de 1000 « par sécurité » affaiblit la relaxation linéaire et rend le MIP très lent. "
        "<b>C'est le choix de modélisation le plus rentable de cette partie.</b>", CELL)], c))

    s += h1("Les étapes", c)
    s.append(step_block(1, "Poser la formulation sur papier",
                        "Le code n'est qu'une traduction : une erreur de modèle coûte bien plus qu'une erreur de syntaxe, et le rapport en dépend.",
                        "Écrire à la main ou en LaTeX variables, domaines, C1 à C3, objectif, avec les indices du sujet (k, i, j, l). "
                        "Valider avec les deux autres rôles les conventions : points de cassure, normalisation, ε, M.",
                        "les deux autres peuvent relire la formulation sans poser de question de notation.", c))
    s.append(step_block(2, "Construire les entrées D<sub>j</sub> (module UTA commun)",
                        "Le même calcul sert au MIP, à l'heuristique et à la prédiction. Un écart d'implémentation ferait diverger les deux modèles.",
                        "Une fonction qui, pour des points x dans [0, 1]<super>n</super>, renvoie le vecteur de dimension n·L des longueurs de pièces "
                        "parcourues (clip(L·x − (l − 1), 0, 1)). D<sub>j</sub> est la différence entre X[j] et Y[j].",
                        "u(x) − u(y) calculé par la fonction coïncide avec celui calculé à la main sur 3 exemples.", c))
    s.append(step_block(3, "Coder le modèle Gurobi dans fit",
                        "C'est le livrable noté. Il doit tourner sur un jeu inconnu, sans réglage manuel.",
                        "gurobipy : variables δ continues, z et e binaires, C1 à C3, objectif min Σ e<sub>j</sub>. <b>Imposer un TimeLimit</b> "
                        "(evaluation.py n'en met pas) et un MIPGap raisonnable, garder la meilleure solution trouvée. "
                        "Fixer la graine (Seed = 123). Après résolution, stocker les δ pour <i>predict_utility</i>.",
                        "fit termine en temps borné et predict_utility renvoie un tableau (n_échantillons, n_clusters).", c))
    s.append(step_block(4, "Valider sur dataset_4, d'abord en petit",
                        "Un MIP qui échoue sur 4000 binaires est difficile à déboguer. Un petit sous-échantillon donne un diagnostic en secondes.",
                        "Tester sur 100, 200, 400 paires tirées au hasard, vérifier à chaque palier pe, ci (avec Z, pour vérifier seulement) "
                        "et le temps. Puis augmenter jusqu'à 2000.",
                        "pe et ci sont calculés sur dataset_4 complet et la montée en taille est documentée.", c))
    s.append(step_block(5, "Étudier ε et recommander une valeur",
                        "Le sujet le demande explicitement. ε arbitre entre « suffisamment strict » et « faisable ».",
                        "Faire varier ε (par exemple 1e-4, 1e-3, 1e-2, 5e-2) sur un même échantillon. Relever objectif, pe, ci, temps, "
                        "et regarder si des paires deviennent inexplicables. Garder ε très supérieur aux tolérances de Gurobi.",
                        "un tableau et un court paragraphe justifiant la valeur recommandée.", c))
    s.append(step_block(6, "Rédiger la section « formulation » du rapport",
                        "C'est ce que le jury lit en premier pour juger si vous avez compris.",
                        "Reprendre l'étape 1, ajouter la discussion de M, de la symétrie des clusters, de l'objectif, et les pistes abandonnées.",
                        "la section tient sur 1 à 2 pages, sans notation non définie.", c))

    s += h1("Pièges à connaître", c)
    s += bullets([
        "<b>Symétrie des clusters</b> : permuter les clusters donne la même solution et ralentit le branch and bound. Fixer l'affectation "
        "de la première paire à k = 1 est une rupture de symétrie simple.",
        "<b>Licence Gurobi limitée</b> (2000 variables et contraintes) : dataset_4 complet avec 4000 binaires dépasse cette limite. "
        "Vérifier avec les enseignants sur quelle licence ils lanceront evaluation.py, ou prévoir un repli (sous-échantillon de paires "
        "dans fit si le modèle dépasse la limite).",
        "<b>ε proche des tolérances</b> : une contrainte « satisfaite » à 1e-6 près peut passer pour valide alors que la marge est nulle.",
        "<b>Valeurs codées en dur</b> (nombre de paires, de critères, K) : le jeu de test est nouveau.",
    ], color=c)

    s += h1("Repères mesurés (indicatifs)", c)
    s.append(P("Gurobi 13, K = 2, L = 5, ε = 1e-3, apprentissage sur un sous-échantillon aléatoire, pe et ci mesurés sur les 2000 paires.", SMALL))
    s.append(Spacer(1, 2))
    s.append(data_table(
        ["Paires d'apprentissage", "Temps", "Statut", "pe", "ci"],
        [["100", "0,3 s", "optimal", "0,889", "0,839"],
         ["200", "1,6 s", "optimal", "0,927", "0,933"],
         ["400", "5,0 s", "optimal", "0,958", "0,968"],
         ["1000", "3,0 s", "optimal", "0,986", "0,989"],
         ["2000", "limite de 120 s atteinte", "écart non fermé", "0,992", "0,992"]],
        [42 * mm, 44 * mm, 36 * mm, 26 * mm, W - 148 * mm]))
    s.append(Spacer(1, 2))
    s.append(P("Effet de ε sur 200 paires : ε = 1e-4, objectif 0, ci 0,905 ; ε = 1e-3, objectif 0 ; ε = 1e-2, objectif 1 (une paire devient inexplicable), "
               "ci 0,939. " + REPERE, SMALL))

    s += ia_section(c, [
        "Contexte : projet de clustering et UTA (K clusters, n critères, L pièces, P paires).",
        "Tâche : coder TwoClustersMIP.fit et predict_utility avec gurobipy.",
        "Variables : delta[k,i,l] >= 0 ; z[j,k] binaire ; e[j] binaire.",
        "Contraintes : C1 somme des delta par cluster = 1 ; C2 D_j.delta_k >= eps - M(1 - z_jk) ;",
        "              C3 somme_k z_jk + e_j >= 1. Objectif : minimiser somme e_j. M = 1 + eps, eps = 1e-3.",
        "Imposer : TimeLimit dans fit, Seed = 123, aucune valeur dure de K ou n, signatures de BaseModel inchangées.",
        "Livrer : le code, puis expliquer le rôle de chaque contrainte.",
    ], [
        "M vaut bien 1 + ε et non une grande constante.",
        "predict_utility renvoie bien (n_échantillons, n_clusters) et les utilités ont la même échelle d'un cluster à l'autre.",
        "Un TimeLimit est posé, et la solution est lue même si le statut n'est pas optimal.",
        "Aucune utilisation de Z dans fit. Aucun chemin ou valeur propre à dataset_4.",
        "Le test à 3 exemples de l'étape 2 passe avant toute chose.",
    ])
    make_pdf(out("01_MIP.pdf"), s, "Projet ORRA · 01 MIP", "01 MIP")


# =====================================================================
# 02 Heuristique
# =====================================================================
def build_02():
    c = C_HEU
    s = [banner("Rôle 2 : l'heuristique", "HeuristicModel : une méthode qui passe à l'échelle",
                f"Branche heuristique · python/models.py · dataset_10 et voitures · {DATE}", c), Spacer(1, 6)]

    s += h1("Objectif de la partie", c)
    s.append(P("Le MIP s'étouffe quand le nombre de paires monte (40 000 sur dataset_10, 23 000 sur les voitures). Il faut une méthode "
               "<b>rapide, raisonnablement précise, lisible</b>, qui retrouve les groupes et apprend une utilité par groupe. "
               "On accepte de perdre la garantie d'optimalité contre la capacité à traiter de vraies données."))
    s.append(Spacer(1, 3))
    s.append(callout("Principe", [P(
        "Comme k-means : alterner « j'affecte chaque paire au cluster qui l'explique le mieux » et « je réapprends l'utilité "
        "de chaque cluster sur ses paires ». Chaque tour ne peut qu'améliorer (ou garder) le nombre de paires expliquées, "
        "donc la méthode converge, mais vers un optimum <b>local</b> : l'initialisation compte beaucoup.", CELL)], c))
    s.append(Spacer(1, 6))
    s.append(flow_strip(["Initialiser les clusters", "Un LP UTA par cluster", "Réaffecter chaque paire",
                         "Stable ? sinon on reboucle", "Garder la meilleure init"], c))

    s += h1("Choix de modélisation et compromis", c)
    s.append(data_table(
        ["Choix", "Option recommandée", "Pourquoi, et ce qu'on perd"],
        [["Ajustement d'un cluster", "LP : min Σ s<sub>j</sub> avec D<sub>j</sub> · δ + s<sub>j</sub> ≥ ε, Σδ = 1, δ, s ≥ 0",
          "Même cadre que le MIP, solveur rapide (scipy HiGHS, pas besoin de Gurobi). Les écarts s<sub>j</sub> remplacent les binaires : on minimise la violation totale, pas le nombre de paires fausses"],
         ["Affectation", "cluster qui maximise la marge D<sub>j</sub> · δ<super>k</super>",
          "Simple et cohérent avec predict_cluster. Les utilités doivent être comparables, d'où la normalisation commune"],
         ["Initialisation", "k-means++ sur les différences X − Y, plusieurs redémarrages",
          "Deux paires proches en X − Y sont plausiblement du même cluster. Une init aléatoire donne de mauvais optima locaux (voir repères)"],
         ["Passage à l'échelle", "sous-échantillon pour les LP, affectation sur tout",
          "La taille du LP croît avec le nombre de paires. Apprendre sur 2000 à 5000 paires par tour suffit souvent, l'affectation reste complète"],
         ["Arrêt", "plus de changement d'affectation, ou plafond d'itérations", "Évite les cycles. Garder la meilleure solution rencontrée"]],
        [32 * mm, 56 * mm, W - 88 * mm]))

    s += h1("Les étapes", c)
    s.append(step_block(1, "Reprendre les conventions UTA communes",
                        "Sans échelle commune, l'affectation par marge maximale compare des choses incomparables.",
                        "Utiliser le module uta.py (ou la même fonction de pièces que le MIP). δ ≥ 0, Σ δ = 1 par cluster, points l/L.",
                        "un test montre que le MIP et l'heuristique donnent la même utilité pour les mêmes δ.", c))
    s.append(step_block(2, "Coder l'ajustement d'un cluster (LP)",
                        "C'est la brique répétée à chaque tour : elle doit être rapide et correcte.",
                        "scipy.optimize.linprog avec la méthode highs. Variables δ puis s<sub>j</sub>. Tester seul sur dataset_4 avec les vrais clusters "
                        "(Z uniquement pour ce test) : pe doit être proche de 1.",
                        "le LP ajuste correctement un cluster connu en moins d'une seconde.", c))
    s.append(step_block(3, "Coder l'alternance et l'initialisation",
                        "C'est le cœur de la méthode et la source principale d'écarts de qualité.",
                        "k-means++ sur X − Y, boucle LP puis réaffectation, plusieurs redémarrages, on garde le meilleur nombre de paires expliquées. "
                        "Graine fixée (123). Gérer un cluster vide (le réinitialiser sur les paires les moins bien expliquées).",
                        "fit tourne sur dataset_4 et dataset_10 sans erreur et de façon reproductible.", c))
    s.append(step_block(4, "Mesurer sur dataset_10 et améliorer",
                        "On juge sur le jeu de test, pas sur l'apprentissage, et sur le ci autant que sur le pe.",
                        "Suivre pe, ci, temps, nombre d'itérations, sur 80 % puis 20 %. Pistes si le ci reste faible : plus de redémarrages, "
                        "affectation « douce » au début, initialisation depuis un MIP sur petit sous-échantillon, plus de paires par LP.",
                        "des courbes qualité contre temps et un réglage justifié des hyperparamètres.", c))
    s.append(step_block(5, "Appliquer aux voitures",
                        "C'est l'intérêt métier : des groupes de clients interprétables.",
                        "Charger avec python/cars_data.py. Découper apprentissage et test par <b>choice_id</b>, jamais par paire (les 5 paires d'un "
                        "même choix sont liées). Ajouter type et carburant (nominaux) avec une valeur libre par niveau. Choisir K par comparaison.",
                        "K justifié, clusters interprétés avec les attributs clients, plafond de 80 % levé ou expliqué.", c))

    s += h1("Pièges à connaître", c)
    s += bullets([
        "<b>La qualité est dans le ci</b>, pas seulement dans le pe : le pe monte avec K et reste élevé même avec de mauvais clusters.",
        "<b>Jumelles des voitures</b> : 20 % des paires ont X = Y sur les critères numériques. Sans type et carburant, elles sont inexplicables.",
        "<b>Nominaux</b> : type et carburant n'ont pas d'ordre. Un coefficient libre par niveau (pas de monotonie) est plus honnête qu'un codage 0, 1, 2.",
        "<b>Cluster vide</b> et <b>cycles</b> : prévoir la réinitialisation et un plafond d'itérations.",
        "<b>Signature</b> : evaluation.py appelle <i>HeuristicModel(n_clusters=3)</i>. Ne pas renommer ce paramètre.",
    ], color=c)

    s += h1("Repères mesurés (indicatifs)", c)
    s.append(data_table(
        ["Cas", "Résultat"],
        [["dataset_4, k-means++ sur X − Y, 2 redémarrages", "1,3 s, 6 itérations, pe 1,000, ci 0,996"],
         ["dataset_4, initialisation aléatoire", "25 itérations, pe 0,686, ci 0,538 : <b>l'initialisation est décisive</b>"],
         ["dataset_10, 4000 paires d'apprentissage, K = 3, 1 redémarrage",
          "26 itérations sans convergence, test pe 0,964 mais ci 0,657 (hasard : 0,556). Clusters mal retrouvés"],
         ["dataset_10, 32 000 paires dans les LP, plusieurs redémarrages", "plus de 10 minutes sans résultat : sous-échantillonner"]],
        [74 * mm, W - 74 * mm]))
    s.append(Spacer(1, 2))
    s.append(P(REPERE, SMALL))

    s += ia_section(c, [
        "Contexte : HeuristicModel pour clustering et UTA, K clusters, n critères, L pièces.",
        "Tâche : implémenter fit par alternance : init k-means++ sur X - Y, LP scipy highs par cluster",
        "  (min somme s_j, D_j.delta + s_j >= eps, somme delta = 1), réaffectation par marge maximale.",
        "Imposer : graine 123, redémarrages multiples, sous-échantillonnage des LP, gestion du cluster vide,",
        "  signature HeuristicModel(n_clusters=3, n_pieces=5), predict_utility de forme (n, K), aucun usage de Z.",
        "Livrer : le code et un petit script qui affiche pe, ci et le temps sur dataset_4.",
    ], [
        "Les δ de tous les clusters sont normalisés pareil (somme à 1) : sinon les marges ne sont pas comparables.",
        "Le découpage voitures se fait par choice_id.",
        "Les redémarrages sont réellement indépendants et le meilleur est conservé selon le nombre de paires expliquées, pas selon la perte LP seule.",
        "Aucun paramètre dur tiré de dataset_10 (par exemple K ou n).",
        "Le temps de fit est mesuré et borné.",
    ])
    make_pdf(out("02_Heuristique.pdf"), s, "Projet ORRA · 02 Heuristique", "02 Heuristique")


# =====================================================================
# 03 Evaluation
# =====================================================================
def build_03():
    c = C_EVA
    s = [banner("Rôle 3 : l'évaluation", "Garantir que tout tourne, comparer, analyser les voitures",
                f"Branche evaluation · evaluation.py, cars_data.py, figures · {DATE}", c), Spacer(1, 6)]

    s += h1("Objectif de la partie", c)
    s.append(P("Vous êtes le <b>garant du rendu</b> : evaluation.py est la seule chose que les enseignants exécutent. Vous "
               "maintenez le pipeline en état de marche tous les jours, produisez les comparaisons et les figures qui alimentent le "
               "rapport, menez l'analyse des voitures, puis assemblez rapport et slides. Ce n'est pas le rôle léger : c'est celui qui "
               "voit tout le projet."))
    s.append(Spacer(1, 3))
    s.append(callout("Ce que vous devez comprendre mieux que les autres", [P(
        "Ce que mesurent pe et ci, ce qu'elles ne mesurent pas, et comment comparer deux modèles <b>honnêtement</b> (même K, même "
        "jeu de test, même temps de calcul rapporté).", CELL)], c))

    s += h1("Les étapes", c)
    s.append(step_block(1, "Test de fumée quotidien",
                        "Un modèle qui ne tourne plus à la veille du rendu ne vaut rien. Mieux vaut détecter le casse tôt.",
                        "Chaque jour : récupérer master et les branches, lancer <b>python evaluation.py data</b> (environnement conda cs_td), noter "
                        "ce qui plante et prévenir le responsable de la branche. Aujourd'hui il plante car les modèles sont des squelettes : c'est attendu.",
                        "une ligne de statut par jour dans un petit journal partagé.", c))
    s.append(step_block(2, "Fiabiliser les données voitures",
                        "Les voitures sont le cas métier, mais le chargement contient des choix qui changent les résultats.",
                        "Utiliser python/cars_data.py (4654 choix, 23 270 paires, min max global, critères inversés). Vérifier le sens des critères "
                        "« moins c'est mieux » en regardant que les choix vont bien vers les prix bas. Fixer le découpage train et test par <b>choice_id</b>.",
                        "un test automatique qui vérifie les formes, les bornes [0, 1] et l'absence de fuite entre train et test.", c))
    s.append(step_block(3, "Comparer MIP et heuristique sur dataset_4",
                        "Montrer ce que l'heuristique perd (ou non) en qualité et ce qu'elle gagne en temps.",
                        "Tableau : modèle, pe, ci, temps, pour plusieurs tailles d'échantillon. Même K, mêmes données, plusieurs graines. "
                        "Préciser ce qui est mesuré sur l'apprentissage et ce qui l'est sur un test.",
                        "un tableau et une figure qualité contre temps utilisables tels quels dans le rapport.", c))
    s.append(step_block(4, "Étude de ε",
                        "Exigence explicite du sujet, partagée avec le rôle MIP.",
                        "Écrire le script qui balaie ε et produit le tableau (objectif, pe, ci, temps). Se mettre d'accord avec le rôle 1 sur "
                        "la valeur recommandée et la phrase qui la justifie.",
                        "figure et recommandation chiffrée.", c))
    s.append(step_block(5, "Tracer les fonctions marginales",
                        "C'est ce qui rend les clusters interprétables : quel critère compte pour quel groupe.",
                        "Une courbe par critère et par cluster à partir des δ. Mêmes axes pour comparer. Légender avec les noms des critères.",
                        "une figure par cluster, lisible sur une slide.", c))
    s.append(step_block(6, "Analyse des voitures",
                        "Montrer qu'on sait tirer un enseignement métier, pas seulement un score.",
                        "Choisir K (comparer 2, 3, 4 sur le test), décrire chaque cluster par ses poids de critères et ses attributs clients "
                        "(college, hsg2, coml5), vérifier la stabilité sur plusieurs graines.",
                        "un paragraphe par cluster, avec une figure.", c))
    s.append(step_block(7, "Assembler rapport et slides",
                        "Le jury lit un document, pas des branches. La cohérence des notations est un critère.",
                        "Voir le guide 04. Uniformiser les notations avec le sujet et relire à froid.",
                        "tout le monde a relu et peut présenter chaque partie.", c))

    s += h1("Pièges à connaître", c)
    s += bullets([
        "<b>Comparer des pe à K différents</b> est trompeur : le pe grimpe avec K.",
        "<b>Mesurer sur l'apprentissage</b> surestime la qualité : évaluer sur un jeu de test, comme le fait evaluation.py.",
        "<b>ci proche du hasard</b> (0,5 pour K = 2, 0,56 pour K = 3) : les clusters ne sont pas retrouvés, même avec un pe élevé.",
        "<b>Chemins et environnement</b> : le projet se lance depuis la racine avec <i>python evaluation.py data</i> dans l'environnement cs_td. "
        "Aucun chemin personnel dans le code versionné.",
        "<b>PDF des enseignants</b> : ne jamais les commiter (dépôt public).",
    ], color=c)

    s += h1("Repères", c)
    s.append(P("Avec les prototypes jetables : MIP sur dataset_4 en quelques secondes jusqu'à 1000 paires, heuristique à 1,3 s sur dataset_4 "
               "avec pe 1,0 et ci 0,996. Sur dataset_10 l'heuristique actuelle atteint ci 0,657 : c'est l'écart à combler. " + REPERE, CELL))

    s += ia_section(c, [
        "Contexte : projet de clustering et UTA. Fichiers : evaluation.py, python/metrics.py, python/cars_data.py.",
        "Tâche : écrire un script qui compare deux modèles (pe, ci, temps) sur dataset_4 pour plusieurs tailles",
        "  d'échantillon et graines, et sauvegarde un tableau CSV et une figure.",
        "Imposer : ne pas modifier evaluation.py ni metrics.py, mêmes K, aucun usage de Z dans fit.",
        "Livrer : le script, la commande pour le lancer, et ce qu'il mesure exactement.",
    ], [
        "Le découpage est identique pour les deux modèles et les graines sont fixées.",
        "Les temps sont mesurés autour de fit seul.",
        "Aucun chemin absolu ni donnée personnelle dans les fichiers versionnés.",
        "Les figures ont des légendes, des unités et des noms de critères lisibles.",
    ])
    make_pdf(out("03_Evaluation.pdf"), s, "Projet ORRA · 03 Évaluation", "03 Évaluation")


# =====================================================================
# 04 Rapport et oral
# =====================================================================
def build_04():
    c = C_REP
    s = [banner("Rapport et oral", "Transformer le travail des trois rôles en un rendu clair et défendable",
                f"Responsable : rôle 3 · relecture : toute l'équipe · {DATE}", c), Spacer(1, 6)]

    s += h1("Objectif", c)
    s.append(P("Le jury juge la <b>compréhension</b> autant que les résultats. Le rapport et l'oral doivent montrer que vous savez "
               "<b>poser</b> le problème, <b>justifier</b> chaque choix de modélisation, <b>mesurer</b> honnêtement et "
               "<b>discuter</b> les limites. Le sujet valorise explicitement les pistes abandonnées."))

    s += h1("Structure conseillée du rapport", c)
    s.append(data_table(
        ["Section", "Contenu", "Responsable"],
        [["1 Problème", "Données, notations du sujet (K, n, L, P), modèle UTA, définition d'une paire expliquée", "3, relu par 1"],
         ["2 MIP", "Variables, contraintes C1 à C3, objectif, choix de M, symétrie, TimeLimit", "1"],
         ["3 Heuristique", "Algorithme, initialisation, passage à l'échelle, complexité", "2"],
         ["4 Étude de ε", "Tableau, interprétation, valeur recommandée", "1 et 3"],
         ["5 Résultats", "MIP et heuristique sur dataset_4, heuristique sur dataset_10, qualité contre temps", "3"],
         ["6 Voitures", "Choix de K, clusters, marginales, interprétation métier", "3 et 2"],
         ["7 Pistes abandonnées et limites", "Ce qui a été essayé et pourquoi on l'a écarté", "tous"]],
        [38 * mm, W - 38 * mm - 26 * mm, 26 * mm]))

    s += h1("Les étapes", c)
    s.append(step_block(1, "Figer le plan et les notations dès maintenant",
                        "Un rapport écrit à la fin par trois personnes se lit comme trois rapports.",
                        "Créer le squelette dans 4_rapport_et_oral/ avec les titres ci-dessus et un tableau de notations unique.",
                        "chaque section a un responsable et un premier paragraphe.", c))
    s.append(step_block(2, "Rédiger au fil de l'eau",
                        "Écrire à chaud garde les raisons des choix. À froid, on ne s'en souvient plus.",
                        "Chaque rôle tient un court journal : essais, échecs, chiffres. Il alimente la section sur les pistes abandonnées.",
                        "le journal est à jour chaque semaine.", c))
    s.append(step_block(3, "Relire à froid",
                        "Le meilleur test est qu'une personne qui n'a pas écrit la partie la comprenne.",
                        "Échanger les sections. Chercher les notations qui changent, les chiffres sans source, les affirmations non mesurées.",
                        "aucune question de notation ne reste.", c))
    s.append(step_block(4, "Préparer l'oral et la restitution croisée du 18 janvier",
                        "Chacun peut être interrogé sur tout. La restitution croisée sert à le vérifier avant le jury.",
                        "Slides courtes : problème, modèle, MIP, heuristique, résultats, voitures, limites. Se faire présenter sa propre partie "
                        "par un autre pendant les 30 minutes prévues. La durée de l'oral n'est pas annoncée : préparer une version courte et une version longue.",
                        "chacun présente une partie qui n'est pas la sienne sans notes.", c))

    s += h1("Règles d'écriture", c)
    s += bullets([
        "Une idée par paragraphe, un chiffre par affirmation, une source (script, tableau) par chiffre.",
        "Toujours écrire le rôle d'une contrainte avant sa formule.",
        "Distinguer apprentissage et test. Indiquer la graine, le K, L et ε de chaque résultat.",
        "Dire ce qui ne marche pas : un échec expliqué vaut mieux qu'un résultat flatteur non vérifié.",
    ], color=c)

    s += h1("Utiliser l'IA pour le rapport", c)
    s += bullets([
        "Lui donner les notations du sujet et vos résultats <b>chiffrés</b> : sans cela elle invente.",
        "Lui demander de reformuler, structurer ou relire, jamais de produire un chiffre ou une référence.",
        "Vérifier chaque formule contre le code et chaque chiffre contre un script.",
        "Relire à voix haute : si vous ne pouvez pas l'expliquer, ne le rendez pas.",
    ], color=c)

    s += h1("Check avant rendu", c)
    s.append(checklist([
        "Notations identiques partout (sujet, code, rapport)",
        "Variables, contraintes et objectif du MIP complets",
        "ε étudié et valeur recommandée",
        "Comparaison MIP et heuristique à K égal",
        "Résultats sur jeu de test",
        "Pistes abandonnées documentées",
        "Figures lisibles avec légendes",
        "Aucun PDF du cours dans le dépôt",
    ], c))
    make_pdf(out("04_Rapport_et_oral.pdf"), s, "Projet ORRA · 04 Rapport et oral", "04 Rapport et oral")


if __name__ == "__main__":
    build_00()
    build_01()
    build_02()
    build_03()
    build_04()
