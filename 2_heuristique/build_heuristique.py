"""Builds 2_heuristique/Heuristique.pdf: how the heuristic was built, step by step.

Run from the repository root:  python 2_heuristique/build_heuristique.py
Numbers come from resultats/heuristic_study.csv (etudes/heuristic_study.py) and
resultats/cars_study.csv (etudes/cars_study.py). Rerun those two scripts first if the code changes.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "0_socle_commun"))

from build_socle import (BLUE, GREEN, MUTED, ORANGE, PURPLE, SMALL, WARN, W, BaseDocTemplate,  # noqa: E402
                         Frame, KeepTogether, P, PageTemplate, Spacer, banner, callout, code_box,
                         data_table, h1, h2, make_canvas, mm, numbered, style, A4)

from reportlab.platypus import Image  # noqa: E402

FIG = os.path.join(HERE, "figures")
OUTPUT = os.path.join(HERE, "Heuristique.pdf")
CELL = style("hcell", fontSize=8.8, leading=12)


def read(path):
    with open(os.path.join(HERE, "resultats", path), encoding="utf-8") as f:
        return list(csv.DictReader(f))


STUDY = read("heuristic_study.csv")
CARS = read("cars_study.csv")


def r(dataset, version_start):
    return next(row for row in STUDY if row["dataset"] == dataset and row["version"].startswith(version_start))


def f2(x):
    return f"{float(x):.3f}".replace(".", ",")


def fig(name, width=W):
    from reportlab.lib.utils import ImageReader

    path = os.path.join(FIG, name)
    w, h = ImageReader(path).getSize()
    return Image(path, width=width, height=width * h / w)


def step(code, title, color, idea, result, lesson):
    """One version: the idea, what we measured, what we learnt (and so what comes next)."""
    lab = lambda t: f"<font name='Body-B' size='7.6' color='#{color.hexval()[2:]}'>{t}</font>&nbsp; "
    head = data_table([f"{code}&nbsp;&nbsp;{title}"], [], [W])
    return [Spacer(1, 4), KeepTogether([head, Spacer(1, 3), P(lab("IDÉE") + idea),
                                        P(lab("RÉSULTAT") + result), P(lab("CE QU'ON EN TIRE") + lesson)])]


def versions_table():
    rows = []
    for label, key in [("V0 une seule UTA", "V0"), ("V1 k-means puis LP", "V1"), ("V2 alternance", "V2 alt"),
                       ("V3 départs k-means + séparabilité", "V3"),
                       ("V5 méthode finale", "V5"), ("Vraie partition (plafond, utilise Z)", "Référence")]:
        a, b = r("dataset_4", key), r("dataset_10", key)
        rows.append([label, f2(a["test_pe"]), f2(a["test_ci"]), f2(b["test_pe"]), f2(b["test_ci"]),
                     f"{float(b['seconds']):.0f} s"])
    return data_table(["Version", "d4 pe", "d4 ci", "d10 pe", "d10 ci", "temps d10"], rows,
                      [62 * mm] + [(W - 62 * mm) / 5] * 5)


def cars_figure():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pair = {int(c["K"]): float(c["test_choice_acc"]) for c in CARS if c["pairs_grouped_by_choice"] == "False"}
    grp = {int(c["K"]): float(c["test_choice_acc"]) for c in CARS if c["pairs_grouped_by_choice"] == "True"}
    rnd = {int(c["K"]): float(c["random_choice_acc"]) for c in CARS if c["pairs_grouped_by_choice"] == "False"}
    grp[1] = pair[1]
    Ks = sorted(pair)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig_, ax = plt.subplots(figsize=(7.2, 2.5))
    ax.plot(Ks, [rnd[k] for k in Ks], color="#9a9a9a", lw=2, ls="--", marker="o", ms=5, label="K fonctions au hasard")
    ax.plot(Ks, [pair[k] for k in Ks], color="#f47230", lw=2, marker="o", ms=5, label="paires indépendantes")
    ax.plot(Ks, [grp[k] for k in Ks], color="#257de0", lw=2, marker="o", ms=5, label="paires groupées par choix")
    ax.set_xticks(Ks)
    ax.set_xlabel("nombre de groupes K")
    ax.set_ylabel("choix bien prédits (test)")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8)
    fig_.tight_layout()
    path = os.path.join(FIG, "voitures.png")
    fig_.savefig(path, dpi=200)
    return fig("voitures.png")


def story():
    s = [banner("L'heuristique, pas à pas", "De la méthode la plus naïve à la méthode retenue, et pourquoi chaque étape",
                "Projet Decision Making · CentraleSupélec x Artefact · 2026-27 · branche heuristique"), Spacer(1, 8)]
    v5_4, v5_10, ref10 = r("dataset_4", "V5"), r("dataset_10", "V5"), r("dataset_10", "Référence")
    s.append(callout("En une phrase", P(
        "Un <b>k-means dont le « centre » de chaque groupe est une fonction UTA</b> : on alterne « ajuster une UTA par "
        "groupe » (un programme linéaire) et « donner chaque paire au groupe qui l'explique le mieux », depuis plusieurs "
        "points de départ, et on garde la solution qui explique le plus de paires puis dont les groupes sont les plus "
        "nettement séparables.", CELL)))
    s.append(Spacer(1, 5))
    s.append(data_table(["", "dataset_4 (test)", "dataset_10 (test)", "voitures (test, K = 3)"],
                        [["Paires expliquées (pe)", f2(v5_4["test_pe"]), f2(v5_10["test_pe"]),
                          f2(next(c for c in CARS if c["K"] == "3" and c["pairs_grouped_by_choice"] == "True")["test_pe"])],
                         ["Groupes retrouvés (ci)", f2(v5_4["test_ci"]), f"{f2(v5_10['test_ci'])} (plafond {f2(ref10['test_ci'])})",
                          "pas de vérité"],
                         ["Temps", f"{float(v5_4['seconds']):.0f} s", f"{float(v5_10['seconds']):.0f} s (budget 240 s)", "2 min environ"]],
                        [44 * mm] + [(W - 44 * mm) / 3] * 3))

    s += h1("Le point de départ")
    s += numbered([
        "<b>Pourquoi pas le MIP ?</b> Il faut une variable binaire par paire et par groupe : 96 000 binaires sur "
        "dataset_10. Hors de portée en quelques minutes.",
        "<b>Ce que le socle nous donne.</b> Si on sait quelles paires vont ensemble, trouver la fonction UTA d'un groupe est "
        "un simple programme linéaire (LP) : minimiser les violations de u(x) − u(y) ≥ ε. Toute la difficulté est donc "
        "<b>la partition</b>. C'est le fil rouge de tout ce qui suit.",
        "<b>Comment on juge.</b> pe et ci sur les 20 % de test de evaluation.py. Z ne sert qu'à noter, jamais à apprendre.",
    ])

    s += h1("La construction, version par version")
    a0, b0 = r("dataset_4", "V0"), r("dataset_10", "V0")
    s += step("V0", "Une seule fonction UTA pour tout le monde", BLUE,
              "Le plus simple possible : un seul LP sur toutes les paires. Si ça suffit, pas besoin de groupes.",
              f"pe test {f2(a0['test_pe'])} sur dataset_4, {f2(b0['test_pe'])} sur dataset_10.",
              "Un seul décideur n'explique qu'une paire sur deux sur dataset_4 : les groupes se contredisent. "
              "Il faut <b>séparer les décideurs</b>.")
    a1, b1 = r("dataset_4", "V1"), r("dataset_10", "V1")
    s += step("V1", "Regrouper d'abord, ajuster ensuite", BLUE,
              "Deux paires du même décideur « améliorent les mêmes critères ». On regroupe donc les paires par k-means sur "
              "leur direction (X − Y normalisé), puis un LP par groupe.",
              f"ci test {f2(a1['test_ci'])} et {f2(b1['test_ci'])} ; pe {f2(a1['test_pe'])} et {f2(b1['test_pe'])}.",
              "Gros progrès, mais le k-means ignore les utilités : une paire mal placée au départ le reste. Il faut pouvoir "
              "<b>corriger la partition avec les fonctions apprises</b>.")
    a2, b2 = r("dataset_4", "V2 alt"), r("dataset_10", "V2 alt")
    a2r, b2r = r("dataset_4", "V2'"), r("dataset_10", "V2'")
    s += step("V2", "Alterner : ajuster, puis réaffecter", BLUE,
              "Le principe du k-means, avec une fonction UTA comme centre : on ajuste une UTA par groupe, on donne chaque "
              "paire au groupe de plus grande marge u<sub>k</sub>(x) − u<sub>k</sub>(y) (la règle même de predict_cluster), "
              "et on recommence jusqu'à stabilité.",
              f"dataset_4 : ci {f2(a2['test_ci'])}, quasiment parfait. dataset_10 : ci {f2(b2['test_ci'])} alors que "
              f"<b>toutes</b> les paires d'apprentissage sont expliquées. Depuis une partition aléatoire : ci "
              f"{f2(a2r['test_ci'])} et {f2(b2r['test_ci'])}.",
              "Deux leçons. Le départ décide de tout (figure ci-dessous). Et une fois pe = 1, plus rien ne pousse "
              "l'alternance : elle s'arrête sur une partition fausse mais cohérente. Vérification : avec la vraie partition, "
              f"le même LP atteint ci {f2(ref10['test_ci'])}. <b>Le LP n'est pas en cause, c'est la partition.</b>")
    s.append(fig("convergence.png", W * 0.92))

    b3 = r("dataset_10", "V3")
    s += step("V3", "Plusieurs départs, mais comment choisir sans Z ?", BLUE,
              "Relancer depuis plusieurs k-means est évident. Le vrai problème est de <b>reconnaître</b> le bon départ : pe vaut "
              "1 partout. Intuition : un vrai groupe est un décideur cohérent, donc ses paires s'expliquent <b>avec de la "
              "marge</b>. On mesure la séparabilité d'une partition : la plus grande marge atteignable par son groupe le "
              "moins cohérent (un petit LP par groupe).",
              f"Sur 8 départs de dataset_10, la séparabilité suit le ci presque parfaitement. L'écart entre le 1er et le 2e "
              f"groupe, qui semblait un bon indice de « netteté », est un <b>faux ami</b> (corrélation négative). "
              f"Meilleur départ retenu : ci test {f2(b3['test_ci'])}.",
              "Un critère sans vérité terrain qui trie correctement les solutions. Reste à savoir s'il marche ailleurs.")
    s.append(fig("critere.png", W * 0.92))

    s += step("V4", "Test sur des données nouvelles : les départs se ressemblent tous", ORANGE,
              "Les profs testent sur un autre jeu. On rejoue V3 sur des données synthétiques à vérité connue (synthetic.py, "
              "2000 paires, n = 4, K = 2).",
              "Échec partiel : sur plusieurs jeux, les k-means retombent tous sur la même partition. Choisir parmi des "
              "candidats identiques ne sert à rien. On ajoute donc des départs <b>vraiment différents</b> : chaque paire va "
              "à celle de K fonctions UTA tirées au hasard qui la préfère le plus.",
              "Premier essai : alterner départs k-means et aléatoires. Sur synthétique, la diversité paie. Mais sur "
              "dataset_10, les départs aléatoires sont lents et ne gagnent jamais : ils mangent le budget, seuls 6 départs "
              "passent, et le bon départ k-means (le 7e) n'est pas joué : ci 0,959. D'où la règle finale : <b>un départ "
              "k-means par défaut, un départ aléatoire seulement si le k-means répète un départ déjà essayé</b>.")
    s += step("V5", "Choisir en deux temps", ORANGE,
              "Quand aucune partition n'est parfaitement séparable (données synthétiques difficiles), toutes les "
              "séparabilités sont négatives et le critère devient bruité. On revient à l'objectif du sujet : d'abord "
              "<b>expliquer le plus de paires</b> (à 0,1 point près), puis, à égalité, la <b>séparabilité</b>.",
              f"dataset_4 : ci test {f2(v5_4['test_ci'])}. dataset_10 : ci test {f2(v5_10['test_ci'])}, au niveau du "
              f"plafond de la vraie partition ({f2(ref10['test_ci'])}). Données synthétiques : figure ci-dessous.",
              "C'est la méthode retenue. Elle est simple (k-means, LP, une règle de choix) et chaque brique répond à un "
              "constat mesuré.")
    s.append(fig("synthetique.png", W * 0.92))

    s += h1("Pistes essayées puis écartées", WARN)
    rows = []
    for label, key, ds, why in [
        ("Pelures : une UTA, on retire ce qu'elle explique, on recommence", "Piste écartée : pelures", "dataset_10",
         "Sur des paires mélangées, le LP trouve un « décideur moyen » qui explique la moitié de chaque groupe, pas un groupe"),
        ("Maximiser la marge dans le LP lui-même (style SVM)", "Piste écartée : marge", "dataset_10",
         "Plus lent et pas meilleur : la marge sert à <b>choisir</b> entre solutions, pas à les ajuster"),
        ("Alterner sur un sous-échantillon de 4000 paires", "Piste écartée : sous", "dataset_10",
         "Trop peu de paires par groupe : beaucoup de partitions fausses deviennent explicables"),
        ("LP discriminant : les paires de l'autre groupe doivent être inversées", "Piste écartée : LP", "dataset_4",
         "Juste sur dataset_4 (K = 2), mais faux sur dataset_10 (mesuré : marge −0,28) et sans gain sur synthétique"),
        ("Départs purement aléatoires (partition au hasard)", "V2'", "dataset_10",
         "L'alternance ne s'en remet jamais"),
    ]:
        row = r(ds, key)
        rows.append([label, f"{ds.replace('dataset_', 'd')} : ci {f2(row['test_ci'])}", why])
    s.append(data_table(["Idée", "Résultat", "Pourquoi on l'écarte"], rows, [58 * mm, 26 * mm, W - 84 * mm]))

    s += h1("La méthode retenue", GREEN)
    s.append(code_box('''
D = encodage des paires (socle)              # u_k(x_j) - u_k(y_j) = D[j] @ theta_k
pour chaque depart, tant que le budget le permet :
    partition initiale : k-means, ou fonctions au hasard si ce k-means repete un depart deja vu
    repeter : un LP par groupe, puis chaque paire au groupe de plus grande marge
              jusqu'a ce que moins de 0,1 % des paires changent de groupe (20 tours au plus)
    noter (paires expliquees arrondies a 0,1 %, separabilite)
garder le meilleur depart selon cet ordre
'''))
    s.append(Spacer(1, 4))
    s.append(data_table(
        ["Réglage", "Valeur", "Pourquoi"],
        [["ε", "10<super>-4</super>", "Convention du socle (marge disponible sur nos données de l'ordre de 10<super>-3</super>)"],
         ["L", "5", "Convention du socle, et nombre de pièces des données d'origine"],
         ["Départs", "10 au plus", "Tous joués sur dataset_4 ; le budget en laisse environ 7 sur dataset_10"],
         ["Budget", "240 s", "Un départ n'est lancé que s'il tient dans le budget ; évaluation totale sous 10 min"],
         ["Arrêt", "0,1 % ou 20 tours", "L'alternance oscille à la fin sur quelques paires : inutile d'attendre zéro"],
         ["Solveur", "scipy (HiGHS)", "Pas de licence Gurobi nécessaire, rapide sur ces LP"]],
        [24 * mm, 28 * mm, W - 52 * mm]))
    s.append(Spacer(1, 6))
    s.append(versions_table())
    s.append(P("pe et ci sur les 20 % de test de evaluation.py. Le budget de temps fixe le nombre de départs : sur une "
               "machine nettement plus lente, moins de départs, donc un résultat un peu moins bon sur dataset_10.", SMALL))

    s += h1("Les voitures", PURPLE)
    k1 = next(c for c in CARS if c["K"] == "1")
    p3 = next(c for c in CARS if c["K"] == "3" and c["pairs_grouped_by_choice"] == "False")
    g3 = next(c for c in CARS if c["K"] == "3" and c["pairs_grouped_by_choice"] == "True")
    s += numbered([
        "<b>Préparation.</b> 4654 choix parmi 6 voitures, soit 23 270 paires (voiture choisie contre chacune des 5 autres). "
        "Type et carburant sont gardés en 0/1 : sans eux, 20 % des paires sont indiscernables. Séparation apprentissage et "
        "test <b>par choix</b>.",
        f"<b>Premier piège : pe ne veut plus rien dire.</b> Dès K = 2, pe test dépasse 0,99, mais K fonctions UTA "
        f"<b>tirées au hasard</b> font déjà {f2(p3['random_pe'])} pour K = 3. Une paire est expliquée si un seul groupe "
        "la préfère : avec plusieurs groupes « opposés », presque tout s'explique. On ajoute donc une mesure exigeante : "
        "la part de choix où un groupe classe la voiture choisie <b>première des 6</b>.",
        f"<b>Second constat : il faut grouper les paires par client.</b> Avec des paires indépendantes, l'heuristique "
        f"répartit les 5 paires d'un même client entre plusieurs groupes : les choix bien prédits tombent à "
        f"{f2(p3['test_choice_acc'])} pour K = 3, moins que le hasard ({f2(p3['random_choice_acc'])}). Le décideur est le "
        "client. On ajoute à fit une option <i>groups</i> : toutes les paires d'un choix vont au groupe qui en explique le "
        f"plus. Résultat : {f2(g3['test_choice_acc'])} pour K = 3, contre {f2(k1['test_choice_acc'])} pour un seul "
        "groupe.",
    ], color=PURPLE)
    s.append(cars_figure())
    s.append(P("Attention : même cette mesure monte avec K pour des fonctions au hasard (courbe grise), car il suffit "
               "qu'<b>un</b> groupe classe la voiture première. On compare donc toujours au hasard <b>à K égal</b> : l'écart "
               "est de " + ", ".join(f"+{float(c['test_choice_acc']) - float(c['random_choice_acc']):.2f}".replace(".", ",")
                                     for c in CARS if c["pairs_grouped_by_choice"] == "True")
               + " pour K = 2, 3, 4.", SMALL))
    s.append(Spacer(1, 4))
    s.append(P("<b>Lecture des groupes (K = 3, paires groupées).</b> Les fonctions trouvées sont très tranchées : un groupe "
               "ne regarde que la <b>vitesse</b>, un autre que la <b>pollution</b>, le troisième <b>évite les voitures de "
               "sport</b> (même poids sur tous les autres types). Dans une version précédente du code, ce troisième "
               "groupe portait sur le carburant : il est instable. C'est typique d'un LP, qui aime les solutions « en "
               "coin » : à lire comme « le critère qui emporte la décision » de chaque type de client, pas comme des "
               "poids fins. Sans "
               "groupement par choix, c'est au contraire le prix qui domine partout. Les attributs connus des clients "
               "(études, âge, trajets) varient peu d'un groupe à l'autre : ces profils de goûts ne recoupent pas ces "
               "catégories.", CELL))

    s += h1("Limites et suites", MUTED)
    s += numbered([
        "<b>Décideurs presque identiques.</b> Sur un jeu synthétique où les deux groupes ont presque les mêmes poids, "
        "aucune version ne dépasse le hasard. Plus de départs aide, sans garantie.",
        "<b>Dépendance au temps de calcul.</b> Sur dataset_10, le résultat dépend du nombre de départs que le budget "
        "permet (0,959 avec un départ de moins). Piste : accélérer chaque départ (LP repartant de la solution précédente).",
        "<b>Comparaison au MIP.</b> À faire sur dataset_4 quand la branche mip sera prête : même socle, même harnais.",
        "<b>Voitures : mesurer sans connaître le groupe du client.</b> Toutes nos mesures supposent qu'on sait quel "
        "groupe utiliser. Pour un nouveau client, il faudrait prédire son groupe (par ses attributs, qui semblent peu "
        "informatifs) : piste pour la branche evaluation. Le choix de K reste à arbitrer avec l'interprétabilité.",
        "<b>Solutions en coin.</b> Un terme de régularisation (préférer des poids étalés à marge égale) donnerait des "
        "fonctions plus nuancées, au prix d'un LP un peu plus lourd.",
    ], color=MUTED)
    s.append(Spacer(1, 6))
    s.append(P("Reproduire : <i>python 2_heuristique/etudes/heuristic_study.py</i> (environ 15 min) et <i>python 2_heuristique/etudes/cars_study.py</i>, "
               "puis <i>python 2_heuristique/build_heuristique.py</i>. Code : <i>python/heuristic.py</i> (briques) et "
               "<i>HeuristicModel</i> dans <i>python/models.py</i>.", SMALL))
    return s


def main():
    doc = BaseDocTemplate(OUTPUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm,
                          bottomMargin=18 * mm, title="L'heuristique, pas à pas", author="Équipe ORRA 2026-27")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(18 * mm, 18 * mm, W, A4[1] - 32 * mm, id="f",
                                                             leftPadding=0, rightPadding=0, topPadding=0,
                                                             bottomPadding=0)])])
    doc.build(story(), canvasmaker=make_canvas("Heuristique · Projet Decision Making 2026-27"))
    print("written", OUTPUT)


if __name__ == "__main__":
    main()
