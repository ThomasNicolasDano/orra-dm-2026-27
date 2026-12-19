"""Builds 0_socle_commun/Socle_commun.pdf, the rationale of the shared foundation of the project.

Run from the repository root:  python 0_socle_commun/build_socle.py
Requires reportlab. Fonts: Segoe UI on Windows, Liberation Sans or DejaVu Sans on Linux and macOS.
The numbers quoted in the text come from python/diagnostics.py and the tests: rerun them if the
data or the code change.
"""

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(ROOT, "0_socle_commun", "Socle_commun.pdf")

# ---------------------------------------------------------------- fonts (first family found wins)
FAMILIES = [
    ("C:/Windows/Fonts/", "segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"),
    ("/usr/share/fonts/truetype/liberation/", "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf",
     "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf"),
    ("/Library/Fonts/", "Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf"),
]
MONOS = ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "/Library/Fonts/Courier New.ttf"]
SYMS = ["C:/Windows/Fonts/seguisym.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def _register():
    for folder, reg, bold, ital, boldital in FAMILIES:
        if os.path.exists(folder + reg):
            for name, f in (("Body", reg), ("Body-B", bold), ("Body-I", ital), ("Body-BI", boldital)):
                pdfmetrics.registerFont(TTFont(name, folder + f))
            pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I",
                                          boldItalic="Body-BI")
            break
    else:
        raise SystemExit("no usable TrueType font found, edit FAMILIES in build_socle.py")
    pdfmetrics.registerFont(TTFont("Mono", next(p for p in MONOS if os.path.exists(p))))
    pdfmetrics.registerFont(TTFont("Sym", next(p for p in SYMS if os.path.exists(p))))


_register()

# ---------------------------------------------------------------- palette (same as docs/guide)
NAVY = colors.HexColor("#1B2A41")
INK = colors.HexColor("#243040")
MUTED = colors.HexColor("#5F6F81")
PAPER = colors.HexColor("#F4F7FB")
LINE = colors.HexColor("#D6DDE6")
TEAL = colors.HexColor("#2A9D8F")
BLUE = colors.HexColor("#2F6FB3")
ORANGE = colors.HexColor("#DE7A22")
GREEN = colors.HexColor("#2E9E6B")
PURPLE = colors.HexColor("#7A4FB5")
WARN = colors.HexColor("#B5473A")
WARN_BG = colors.HexColor("#FBF1EF")
WHITE = colors.white
W = A4[0] - 36 * mm


def hexs(c):
    return "#" + c.hexval()[2:]


def style(name, **kw):
    base = dict(fontName="Body", fontSize=9.6, leading=13.6, textColor=INK, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


BODY = style("body", spaceAfter=4)
SMALL = style("small", fontSize=8.4, leading=11.6, textColor=MUTED)
H1 = style("h1", fontName="Body-B", fontSize=15, leading=19, textColor=NAVY, spaceBefore=8, spaceAfter=3)
H2 = style("h2", fontName="Body-B", fontSize=11, leading=14.5, textColor=NAVY, spaceBefore=8, spaceAfter=3)
CELL = style("cell", fontSize=8.8, leading=12)
CELLB = style("cellb", fontName="Body-B", fontSize=8.8, leading=12)
CELLH = style("cellh", fontName="Body-B", fontSize=8.6, leading=11.5, textColor=WHITE)
LIST = style("list", fontSize=9.4, leading=13.2, leftIndent=14, firstLineIndent=-14, spaceAfter=2.5)
TITLE = style("title", fontName="Body-B", fontSize=28, leading=33, textColor=WHITE)
SUB = style("sub", fontSize=12.5, leading=16.5, textColor=colors.HexColor("#CFE3F2"))
META = style("meta", fontSize=8.8, leading=12, textColor=colors.HexColor("#9FB4C7"))
CODE = style("code", fontName="Mono", fontSize=7.9, leading=10.6, textColor=colors.HexColor("#1F3A5F"))
LABEL = style("label", fontName="Body-B", fontSize=7.6, leading=10, textColor=MUTED)


def P(text, st=BODY):
    return Paragraph(text, st)


def numbered(items, st=LIST, color=TEAL):
    return [P(f"<font name='Body-B' color='{hexs(color)}'>{i}.</font>&nbsp; {t}", st)
            for i, t in enumerate(items, 1)]


def rule(color=LINE, thickness=0.6):
    t = Table([[""]], colWidths=[W], rowHeights=[thickness])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color)] + _nopad()))
    return t


def _nopad(cells=((0, 0), (-1, -1))):
    a, b = cells
    return [("LEFTPADDING", a, b, 0), ("RIGHTPADDING", a, b, 0), ("TOPPADDING", a, b, 0),
            ("BOTTOMPADDING", a, b, 0)]


def h1(text, color=TEAL):
    return [CondPageBreak(60 * mm), P(text, H1), rule(color, 1.4), Spacer(1, 6)]


def h2(text):
    return [CondPageBreak(35 * mm), P(text, H2)]


def banner(title, subtitle, meta):
    inner = Table([[P(title, TITLE)], [P(subtitle, SUB)], [Spacer(1, 5)], [P(meta, META)]],
                  colWidths=[W - 16 * mm])
    inner.setStyle(TableStyle(_nopad() + [("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    outer = Table([[inner], [""]], colWidths=[W], rowHeights=[None, 3.2 * mm])
    outer.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (0, 1), (-1, 1), TEAL),
                               ("LEFTPADDING", (0, 0), (-1, 0), 8 * mm), ("TOPPADDING", (0, 0), (-1, 0), 8 * mm),
                               ("BOTTOMPADDING", (0, 0), (-1, 0), 7 * mm)] + _nopad(((0, 1), (-1, 1)))))
    return outer


def callout(title, body, color=TEAL, bg=PAPER):
    content = [P(f"<font name='Body-B' size='8' color='{hexs(color)}'>{title.upper()}</font>",
                 style("ctl", leading=11, spaceAfter=2))]
    content += body if isinstance(body, list) else [body]
    t = Table([["", content]], colWidths=[2 * mm, W - 2 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), bg),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, 0), 9),
                           ("RIGHTPADDING", (1, 0), (1, 0), 9), ("TOPPADDING", (1, 0), (1, 0), 6),
                           ("BOTTOMPADDING", (1, 0), (1, 0), 7)] + _nopad(((0, 0), (0, 0)))))
    return t


def code_box(text):
    lines = text.strip("\n").split("\n")
    body = [P(line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;")
              or "&nbsp;", CODE) for line in lines]
    t = Table([[body]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF3F9")),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def data_table(header, rows, widths, first_bold=True):
    data = [[P(h, CELLH) for h in header]] + [[P(c, CELLB if (j == 0 and first_bold) else CELL)
                                               for j, c in enumerate(r)] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def decision(code, title, color, decided, why, consequences, in_code):
    """One decision card: what we decided, why, what it implies, where it lives in the code."""
    lab = lambda t: P(f"<font name='Body-B' size='7.6' color='{hexs(color)}'>{t}</font>",
                      style("dl", leading=10, spaceBefore=5, spaceAfter=1.5))
    head = Table([[P(f"<font color='white' name='Body-B' size='10.5'>{code}</font>",
                     style("dc", alignment=1, leading=13)),
                   P(title, style("dt", fontName="Body-B", fontSize=11.2, leading=14.5, textColor=NAVY))]],
                 colWidths=[13 * mm, W - 13 * mm])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (1, 0), (1, 0), 8), ("TOPPADDING", (0, 0), (-1, -1), 4),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (0, 0), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    box = Table([[P(decided, style("dd", fontSize=9.6, leading=14.6, textColor=NAVY))]], colWidths=[W])
    box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PAPER), ("LINEBEFORE", (0, 0), (0, 0), 2.2, color),
                             ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                             ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    out = [Spacer(1, 6), KeepTogether([head, Spacer(1, 4), P("<font name='Body-B' size='7.6' color='%s'>LA DÉCISION"
                                                                "</font>" % hexs(color), style("dl0", leading=10,
                                                                                                spaceAfter=1.5)),
                                       box])]
    whys = [P(t) for t in why]
    cons = numbered(consequences, color=color)
    out += [KeepTogether([lab("POURQUOI"), whys[0]])] + whys[1:]
    out += [KeepTogether([lab("CONSÉQUENCES"), cons[0]])] + cons[1:]
    out += [KeepTogether([lab("DANS LE CODE"),
                          P(in_code, style("dcode", fontSize=8.9, leading=12.4, textColor=MUTED))])]
    return out


def make_canvas(label):
    class Numbered(canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            for state in self._saved:
                self.__dict__.update(state)
                self.setFont("Body", 7.8)
                self.setFillColor(MUTED)
                self.drawString(18 * mm, 10 * mm, label)
                self.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{self._pageNumber} / {total}")
                self.setStrokeColor(LINE)
                self.setLineWidth(0.5)
                self.line(18 * mm, 13.5 * mm, A4[0] - 18 * mm, 13.5 * mm)
                super().showPage()
            super().save()

    return Numbered


# ================================================================ CONTENT
def u(k="k", i="i", x="x<sub>i</sub><super>l</super>"):
    return f"u<sub>{i}</sub><super>{k}</super>({x})"


EPS = "ε"


def story():
    s = []
    s.append(banner("Socle commun", "Ce que le MIP et l'heuristique partagent, pourquoi, et comment c'est codé",
                    "Projet Decision Making · CentraleSupélec x Artefact · 2026-27<br/>"
                    "Branche socle-commun, intégrée dans master le 18 décembre 2026"))
    s.append(Spacer(1, 10))

    s.append(P("<b>À quoi sert ce document.</b> Il explique chaque choix commun du projet : ce qu'on a décidé, pourquoi, "
               "ce que ça change pour la suite et où ça se trouve dans le code. Il se lit sans le code et sans le sujet. "
               "Chacun doit l'avoir lu avant de toucher à <i>TwoClustersMIP</i> ou à <i>HeuristicModel</i>, et il sert "
               "de matière première aux parties « conventions » et « démarche » du rapport."))
    s.append(P("<b>Ce qu'il ne contient pas.</b> Ni la formulation du MIP ni la méthode heuristique. Ce sont les deux "
               "chantiers qui démarrent maintenant, sur leurs branches. Le socle fixe seulement le terrain commun sur "
               "lequel ils s'appuient, pour que les deux modèles produisent des résultats comparables et que les trois "
               "membres de l'équipe travaillent sans se marcher dessus."))

    s += h2("Les décisions en un coup d'œil")
    s.append(data_table(
        ["#", "Décision", "Valeur retenue", "Où"],
        [["D1", "Paramètres des fonctions", f"le tableau des {u()}, de forme (K, n, L+1)", "uta.UTAFunctions"],
         ["D2", "Points de cassure", "L pièces égales, x<sub>i</sub><super>l</super> = l / L sur [0, 1]",
          "uta.CriteriaScale"],
         ["D3", "Normalisation", f"{u(x='x<sub>i</sub><super>0</super>')} = 0 et "
                                 f"Σ<sub>i</sub> {u(x='x<sub>i</sub><super>L</super>')} = 1, pour chaque k",
          "uta.check_values"],
         ["D4", "Monotonie", "fonctions marginales croissantes au sens large", "uta.check_values"],
         ["D5", "Encodage linéaire", "u<sub>k</sub>(x) − u<sub>k</sub>(y) = D<sub>j</sub> · θ<sub>k</sub>",
          "uta.pair_differences"],
         ["D6", f"Marge {EPS}", f"{EPS} = 10<super>-4</super> par défaut, grille d'étude commune",
          "uta.DEFAULT_EPSILON"],
         ["D7", "Constante big-M", f"M = 1 + {EPS}", "uta.big_m"],
         ["D8", "Interface des modèles", "classe mère UTAClusterModel, seul fit change", "models.py"],
         ["D9", "Lecture des métriques", "plafond de ci mesuré, préférence stricte", "experiments.evaluate"],
         ["E1", "Organisation du code", "un fichier par responsabilité, rien de partagé dans les classes",
          "python/"],
         ["E2", "Reproductibilité", "graine 123, générateur local, découpage identique à evaluation.py",
          "common.make_rng"],
         ["E3", "Dépendances", "gurobipy importé dans fit seulement", "models.py"],
         ["E4", "Mesure et traçabilité", "un seul harnais, résultats datés avec le commit",
          "experiments.py, results/"],
         ["E5", "Données synthétiques", "générateur à vérité connue, paires « disputées »", "synthetic.py"],
         ["E6", "Tests", "pytest, 41 tests, intégration continue GitHub", "tests/"],
         ["E7", "Règles git", "socle modifié seulement par pull request relue", "§ 4 (E7) et § 6"]],
        [9 * mm, 36 * mm, W - 9 * mm - 36 * mm - 44 * mm, 44 * mm]))

    # ------------------------------------------------------------ 1
    s.append(PageBreak())
    s += h1("1. Pourquoi un socle commun")
    s.append(P("Le projet demande deux modèles qui répondent à la même question : retrouver K groupes de décideurs "
               "et, pour chacun, une fonction d'utilité additive UTA. Le MIP le fait de façon exacte sur un petit jeu "
               "(dataset_4), l'heuristique de façon approchée sur de gros jeux (dataset_10, voitures). Quatre raisons "
               "concrètes obligent à partager une partie du code avant d'écrire l'un ou l'autre."))
    s += numbered([
        "<b>La métrique compare des utilités entre clusters.</b> <i>predict_cluster</i>, fourni par les enseignants, "
        "affecte une paire au cluster où u<sub>k</sub>(x) − u<sub>k</sub>(y) est le plus grand. Si un cluster vit sur "
        "une échelle de 0 à 10 et un autre de 0 à 1, le premier gagne presque toujours, quelle que soit la qualité du "
        "modèle. Il faut une échelle commune, et elle doit être garantie par construction, pas par vigilance.",
        "<b>Le rapport compare le MIP et l'heuristique.</b> C'est l'argument central : qualité contre temps de calcul "
        "sur dataset_4. Cette comparaison n'a de sens que si les deux modèles décrivent les fonctions de la même "
        "manière, calculent les utilités avec le même code et sont mesurés par le même harnais.",
        "<b>Trois personnes, un seul fichier noté.</b> <i>models.py</i> contient les deux classes notées. Tout ce qui "
        "est partagé doit vivre ailleurs, sinon chaque modification commune crée un conflit git entre les branches "
        "<i>mip</i> et <i>heuristique</i>.",
        "<b>Un jeu de test inconnu.</b> Les enseignants relancent <i>evaluation.py</i> sur d'autres données du même "
        "format. Le code commun doit contrôler ses entrées et ne rien supposer de propre à nos fichiers.",
    ])
    s.append(Spacer(1, 4))
    s.append(callout("Principe directeur", P(
        "On met en commun <b>ce qui doit être identique</b> dans les deux modèles (représentation, conventions, "
        "mesure). On laisse libre <b>ce qui relève du choix de méthode</b> (variables binaires, objectif, algorithme, "
        "réglages du solveur). En cas de doute, une chose est commune si une divergence entre les deux branches "
        "fausserait la comparaison ou la note.", CELL)))

    s += h2("Ce qui est commun, ce qui ne l'est pas")
    s.append(data_table(
        ["Commun (ce socle)", "Propre au MIP (branche mip)", "Propre à l'heuristique (branche heuristique)"],
        [["Notations du sujet et leur traduction en code", "Variables binaires d'affectation et d'erreur",
          "Algorithme (alternance, EM, autre)"],
         ["Représentation et encodage des fonctions UTA", "Fonction objectif", "Initialisation des clusters"],
         ["Points de cassure, normalisation, monotonie", "Contraintes de couverture des paires",
          "Solveur des sous-problèmes (scipy, Gurobi...)"],
         [f"{EPS} par défaut et grille d'étude, big-M", "Réglages Gurobi (TimeLimit, MIPGap, tolérances)",
          "Critère d'arrêt, redémarrages, sous-échantillonnage"],
         ["Interface des modèles et predict_utility", f"Étude de {EPS} et recommandation finale",
          "Traitement des voitures (catégoriels, choix de K)"],
         ["Mesure, traçabilité, données synthétiques, tests", "Section « formulation » du rapport",
          "Section « heuristique » du rapport"]],
        [W / 3] * 3, first_bold=False))

    # ------------------------------------------------------------ 2
    s += h1("2. Ce que disent les données")
    s.append(P("Avant de fixer des conventions, on a mesuré les données. Ces constats fondent plusieurs décisions plus "
               "bas. Ils utilisent la vérité terrain Z, ce qui est permis pour <b>vérifier</b> mais interdit pour "
               "apprendre : le script <i>python/diagnostics.py</i> qui les produit n'est importé par aucun modèle."))
    s.append(data_table(
        ["Constat", "Mesure", "Ce qu'on en tire"],
        [["C1. Échelle", "Toutes les valeurs sont dans [0, 1], sans valeur manquante",
          "Des points de cassure fixes sur [0, 1] conviennent (D2)"],
         ["C2. Paires choisies", "0 % de paires où une alternative domine l'autre sur tous les critères. "
                                 "La différence moyenne X − Y d'un cluster est de signe opposé à celle de l'autre",
          "Les paires ont été sélectionnées pour opposer les clusters. Le générateur synthétique l'imite (E5)"],
         ["C3. Nombre de pièces", "Avec les vrais clusters, L = 5 et L = 10 expliquent toutes les paires. "
                                  "L = 1, 2, 3, 4, 6, 8 n'y arrivent pas",
          "Les données viennent de fonctions à 5 pièces de points l/5. L = 5 est le bon défaut (D2)"],
         ["C4. Marge disponible", "Marge maximale atteignable par cluster, L = 5 : 0,00218 et <b>0,00099</b> "
                                  "(dataset_4) ; 0,00402, 0,00242 et 0,00360 (dataset_10)",
          f"Avec {EPS} = 10<super>-3</super>, un cluster de dataset_4 ne peut plus être expliqué en entier (D6)"],
         ["C5. Besoin de clusters", "Une seule fonction UTA pour toutes les paires : marge maximale −0,19 "
                                    "(dataset_4) et −0,22 (dataset_10)",
          "Une utilité unique ne suffit pas, le clustering est indispensable"]],
        [30 * mm, 78 * mm, W - 108 * mm]))
    s.append(Spacer(1, 4))
    s.append(P("La <b>marge maximale</b> d'un ensemble de paires est la plus grande valeur t telle qu'une fonction UTA "
               "normalisée et croissante donne u(x) − u(y) ≥ t sur toutes ses paires. Elle se calcule par un programme "
               "linéaire (fonction <i>max_margin</i> de <i>diagnostics.py</i>). Positive, toutes les paires sont "
               f"explicables avec n'importe quel {EPS} inférieur. Négative, aucune fonction n'y arrive.", SMALL))

    # ------------------------------------------------------------ 3
    s += h1("3. Décisions de modélisation")
    s.append(P("Notations du sujet, reprises telles quelles : K clusters (indice k), n critères (indice i), L pièces "
               "par fonction marginale (indice l), P paires (indice j). La paire j dit que x<super>(j)</super> est "
               f"préféré à y<super>(j)</super>. Les inconnues sont les valeurs {u()} des fonctions marginales aux "
               "points de cassure, et l'utilité du cluster k est u<sub>k</sub>(x) = Σ<sub>i</sub> "
               f"{u(x='x<sub>i</sub>')}."))

    s += decision(
        "D1", "Les paramètres sont les valeurs aux points de cassure", BLUE,
        f"Une solution, quel que soit le modèle qui l'a trouvée, est un tableau <b>values</b> de forme (K, n, L+1) "
        f"qui contient {u()}. On l'appelle le paramétrage canonique. Un second paramétrage, équivalent, est accepté "
        f"en entrée : les <b>incréments</b> {u()} − {u(x='x<sub>i</sub><super>l−1</super>')}, de forme (K, n, L).",
        [f"Le sujet impose les {u()} comme notation. Les stocker tels quels permet d'écrire le rapport, le code et les "
         "figures avec les mêmes objets, sans traduction.",
         "Les incréments restent utiles : avec eux, la monotonie devient une simple positivité (incrément ≥ 0) et la "
         "normalisation une somme égale à 1. C'est la forme la plus pratique pour un programme linéaire ou une "
         "descente de gradient. On autorise donc les deux en entrée, mais on n'en stocke qu'une seule, pour qu'il "
         "n'y ait jamais deux vérités."],
        ["Les deux modèles finissent leur fit en appelant <i>_set_solution(values=...)</i> ou "
         "<i>_set_solution(increments=...)</i>. Rien d'autre n'est stocké pour prédire.",
         "Toutes les analyses (poids des critères, figures, tableaux du rapport) lisent ce même tableau, donc "
         "s'appliquent aux deux modèles sans adaptation.",
         "Les conversions entre les deux formes sont testées (aller-retour exact)."],
        "uta.py : UTAFunctions (classe qui porte values et l'échelle), values_to_increments, increments_to_values. "
        "models.py : UTAClusterModel._set_solution.")

    s += decision(
        "D2", "L pièces égales sur [0, 1], points x<sub>i</sub><super>l</super> = l / L", BLUE,
        "Chaque critère est découpé en L intervalles de même longueur. Le modèle apprend son échelle pendant fit : "
        "c'est [0, 1], élargi seulement si les données d'apprentissage en sortent. En prédiction, une valeur hors de "
        "l'échelle est ramenée à la borne la plus proche. L vaut 5 par défaut, comme dans evaluation.py.",
        ["L'article UTA de 1982 découpe l'intervalle [min, max] observé. Ici, ce serait une erreur. Les données sont "
         "déjà dans [0, 1] et le constat C3 montre qu'elles ont été générées avec des points exactement à l/5. "
         "Des bornes tirées des données (par exemple 0,00002 et 0,99993) décaleraient légèrement les points de cassure "
         "et, sur un autre échantillon, casseraient cette correspondance exacte.",
         "Garder [0, 1] comme socle mais l'élargir si besoin protège contre un jeu de test qui sortirait de [0, 1] "
         "(données brutes, voitures mal normalisées) sans rien changer sur nos jeux.",
         "Ramener les valeurs hors échelle à la borne revient à prolonger chaque fonction marginale par une constante. "
         "C'est le seul prolongement compatible avec la monotonie qui ne suppose rien au-delà des données vues."],
        ["Le MIP et l'heuristique utilisent exactement les mêmes points de cassure : pas d'écart possible.",
         "Changer L (étude de sensibilité) se fait par le seul paramètre n_pieces. Le constat C3 dit à quoi "
         "s'attendre : L = 10 marche aussi, L = 8 non, car ses points ne contiennent pas ceux de L = 5.",
         "Le chargeur des voitures (cars_data.py) met déjà chaque critère dans [0, 1] : il est compatible tel quel."],
        "uta.py : breakpoints, CriteriaScale (from_pairs, transform, breakpoints). Appelé une fois par "
        "UTAClusterModel._prepare_fit.")

    s += decision(
        "D3", "Normalisation : utilité nulle au plus bas, utilité totale égale à 1", BLUE,
        f"Pour chaque cluster k : {u(x='x<sub>i</sub><super>0</super>')} = 0 pour tout critère i, et "
        f"Σ<sub>i</sub> {u(x='x<sub>i</sub><super>L</super>')} = 1. Toute utilité est donc comprise entre 0 et 1.",
        ["<b>Sans normalisation, le problème n'a pas de solution unique.</b> Multiplier toutes les utilités d'un "
         "cluster par 2, ou leur ajouter une constante, ne change aucune préférence. Il faut fixer une échelle, et "
         "c'est celle de l'article UTA.",
         "<b>Elle rend les clusters comparables</b>, ce qu'exige <i>predict_cluster</i> (raison 1 du § 1). Chaque "
         "cluster dispose du même « budget » d'utilité, égal à 1.",
         f"<b>Elle empêche la solution triviale.</b> Sans elle, toutes les utilités à 0 satisferaient la monotonie. "
         f"Avec elle, la marge {EPS} prend un sens absolu : c'est une fraction de l'utilité totale.",
         "<b>Elle borne les différences</b> u<sub>k</sub>(x) − u<sub>k</sub>(y) entre −1 et 1, ce qui donne la "
         "plus petite constante big-M valide (D7).",
         f"Lecture utile pour l'oral : {u(x='x<sub>i</sub><super>L</super>')} est le <b>poids</b> du critère i dans "
         "le cluster k. Les poids d'un cluster somment à 1."],
        ["Le MIP doit écrire ces contraintes. L'heuristique doit les respecter dans chacun de ses sous-problèmes.",
         "À la fin de fit, la solution est contrôlée avec une tolérance large (10<super>-4</super>) pour attraper une "
         "erreur de modélisation, puis projetée exactement sur les conventions pour effacer le bruit numérique du "
         "solveur. Une solution fausse provoque une erreur explicite au lieu d'un score bizarre.",
         "<i>criteria_weights</i> donne directement le tableau (K, n) des poids, prêt pour le rapport."],
        "uta.py : check_values, normalize_values, criteria_weights. models.py : SOLVER_TOLERANCE, _set_solution.")

    s += decision(
        "D4", "Fonctions marginales croissantes sur tous les critères", BLUE,
        f"{u(x='x<sub>i</sub><super>l+1</super>')} ≥ {u()} pour tout k, i, l. On suppose « plus grand est mieux » "
        "sur chaque critère.",
        ["C'est l'hypothèse de base de la méthode UTA, et ce qui rend le modèle interprétable : un critère ne peut "
         "pas devenir moins désirable en s'améliorant.",
         "Croissante <b>au sens large</b> (et non stricte) laisse le modèle dire qu'un critère ne compte pas du tout "
         "pour un cluster (poids nul). C'est une information intéressante, pas une erreur.",
         "Pour les voitures, <i>cars_data.py</i> retourne déjà les critères où « plus petit est mieux » (prix, "
         "pollution, coût, temps d'accélération). Pour les critères nominaux (type, carburant) codés en 0/1, la "
         "monotonie <b>ne coûte rien</b> : chaque voiture a exactement une modalité à 1, donc seule la différence "
         "entre modalités compte, et on peut toujours la rendre positive en ajoutant une constante. Aucune exception "
         "n'est donc nécessaire dans le socle."],
        ["Une seule règle pour tous les critères, pas de cas particulier à gérer dans le MIP ni dans l'heuristique.",
         "Si un jour un critère devait être décroissant, on l'inverse dans le chargeur de données (1 − x), jamais "
         "dans le modèle."],
        "uta.py : check_values (contrôle), normalize_values (projection). Paramétrage par incréments : monotonie "
        "équivalente à incréments ≥ 0.")

    s += decision(
        "D5", "Une utilité linéaire en ses paramètres, calculée par un seul encodage", BLUE,
        "Pour une valeur x<sub>i</sub> située dans la pièce l, avec t sa position relative dans cette pièce, "
        f"{u(x='x<sub>i</sub>')} = (1 − t) {u()} + t {u(x='x<sub>i</sub><super>l+1</super>')}. "
        "Chaque alternative est donc encodée par un vecteur de poids φ(x) de taille n(L+1), et chaque paire j par "
        "D<sub>j</sub> = φ(x<super>(j)</super>) − φ(y<super>(j)</super>). Alors "
        "u<sub>k</sub>(x<super>(j)</super>) − u<sub>k</sub>(y<super>(j)</super>) = D<sub>j</sub> · θ<sub>k</sub>, "
        "où θ<sub>k</sub> est le tableau des valeurs du cluster k mis à plat.",
        ["C'est ce qui rend tout le projet linéaire : à affectation des paires fixée, apprendre les fonctions est un "
         "programme linéaire. Seules les affectations aux clusters sont combinatoires. Le MIP comme l'heuristique "
         "reposent sur cette propriété.",
         "Si chaque modèle codait sa propre interpolation, une petite différence (traitement de x = 1, d'une valeur "
         "pile sur un point de cassure) suffirait à faire diverger les utilités et à fausser la comparaison. "
         "Un seul encodage, testé, supprime ce risque.",
         "La matrice D se calcule une fois pour toutes avant de résoudre : 40 002 paires de dataset_10 en 0,05 s."],
        ["Le MIP écrit ses contraintes de préférence comme D[j] @ θ<sub>k</sub> ≥ ... sans recalculer "
         "d'interpolation. L'heuristique fait de même dans ses sous-problèmes.",
         "predict_utility utilise le même encodage, donc ce que le solveur a vu est exactement ce qui est noté.",
         "L'ordre des colonnes est fixé : critère d'abord, puis point de cassure (colonne i(L+1) + l). "
         "Il correspond à values[k].ravel()."],
        "uta.py : interpolation_weights (base des valeurs), piece_fractions (base des incréments), "
        "pair_differences. models.py : UTAClusterModel._pair_differences.")

    s += decision(
        "D6", f"Marge {EPS} = 10<super>-4</super> par défaut, et une grille d'étude commune", BLUE,
        f"Une paire j est expliquée par le cluster k si u<sub>k</sub>(x<super>(j)</super>) − "
        f"u<sub>k</sub>(y<super>(j)</super>) ≥ {EPS}. Valeur par défaut : {EPS} = 10<super>-4</super>. "
        f"L'étude demandée par le sujet se fait sur la grille commune {EPS} parmi {{0 ; 10<super>-5</super> ; "
        "10<super>-4</super> ; 5·10<super>-4</super> ; 10<super>-3</super> ; 5·10<super>-3</super> ; "
        "10<super>-2</super>}.",
        [f"<b>Pourquoi pas plus grand.</b> Les guides du projet proposaient 10<super>-3</super>. Le constat C4 montre "
         f"que c'est déjà trop : même avec les vrais clusters, la plus grande marge possible sur le second cluster de "
         f"dataset_4 vaut 0,00099. Avec {EPS} = 10<super>-3</super>, au moins une paire de ce cluster devient "
         "inexplicable, et le MIP serait pénalisé pour une raison purement numérique.",
         f"<b>Pourquoi pas zéro.</b> La métrique PairsExplained compte une paire comme expliquée si "
         f"u<sub>k</sub>(x) − u<sub>k</sub>(y) > 0, strictement. Avec {EPS} = 0, le MIP peut « expliquer » une paire "
         "par une égalité parfaite, que la métrique refuse. Exemple concret : mettre tout le poids sur le dernier "
         "morceau d'un seul critère donne une utilité nulle sous 0,8, donc u(x) = u(y) pour environ deux paires "
         "sur trois. Avec ε = 0, ces égalités comptent comme des explications : le MIP peut « expliquer » la plupart des paires "
         "sans rien apprendre, et la métrique ne lui en accorde qu'une fraction.",
         f"<b>Pourquoi 10<super>-4</super>.</b> Il faut rester loin au-dessus des tolérances des solveurs (Gurobi "
         f"accepte une violation de 10<super>-6</super> sur les contraintes et considère entière une variable à "
         f"10<super>-5</super> près). 10<super>-4</super> laisse un facteur 10 de sécurité des deux côtés : sous la "
         "marge disponible, au-dessus du bruit numérique.",
         f"<b>Pourquoi une grille commune.</b> Le sujet demande de comparer plusieurs {EPS} et de recommander une "
         "valeur. Si le MIP et l'heuristique utilisent la même grille, leurs résultats tiennent dans un même tableau. "
         "La grille encadre la marge disponible mesurée (environ 10<super>-3</super>) : on doit voir le "
         "décrochage de part et d'autre."],
        [f"La recommandation finale de {EPS} reste à la charge de la branche mip, à partir de l'étude. Le défaut "
         "du socle est un point de départ argumenté, pas une conclusion.",
         "Recommandation au MIP : régler IntFeasTol de Gurobi à 10<super>-9</super>, pour qu'une variable "
         "d'affectation à 0,99999 ne relâche pas la contrainte d'une quantité comparable à ε.",
         "evaluate() rapporte aussi min_margin_share, la part des paires dont la meilleure marge atteint ε. "
         "C'est la lecture « au sens du modèle » de pe, utile pour l'étude."],
        "uta.py : DEFAULT_EPSILON, EPSILON_GRID. models.py : paramètre epsilon de UTAClusterModel. "
        "diagnostics.py : max_margin.")

    s += decision(
        "D7", f"Constante big-M égale à 1 + {EPS}", BLUE,
        f"Dans toute contrainte du type u<sub>k</sub>(x<super>(j)</super>) − u<sub>k</sub>(y<super>(j)</super>) ≥ "
        f"{EPS} − M (1 − z<sub>jk</sub>), on prend M = 1 + {EPS}, jamais une grande valeur « par sécurité ».",
        [f"Grâce à D3, la différence d'utilité est au moins −1. Quand z<sub>jk</sub> = 0, il suffit que "
         f"{EPS} − M ≤ −1, donc M = 1 + {EPS} rend la contrainte inactive. C'est la plus petite valeur valide.",
         "Un M trop grand ne change pas l'ensemble des solutions entières mais affaiblit énormément la relaxation "
         "linéaire, qui guide la recherche du solveur. Le MIP devient beaucoup plus lent, et un M de 1000 combiné "
         f"à la tolérance d'intégralité ouvre la porte à de fausses explications (1000 × 10<super>-5</super> = "
         f"10<super>-2</super>, cent fois {EPS})."],
        ["Le MIP utilise <i>big_m(self.epsilon)</i> au lieu d'écrire une constante.",
         "Si un jour la normalisation changeait, la valeur de M changerait au même endroit, avec la preuve dans "
         "la docstring."],
        "uta.py : big_m.")

    s += decision(
        "D8", "Une classe mère commune : seul fit diffère d'un modèle à l'autre", BLUE,
        "TwoClustersMIP et HeuristicModel héritent de <b>UTAClusterModel</b>, elle-même fille du BaseModel des "
        "enseignants (non modifié). Elle fournit les contrôles d'entrée, l'échelle des critères, predict_utility, "
        "les poids des critères et un résumé lisible. Chaque modèle n'écrit que fit, en trois temps fixes : "
        "préparer, résoudre, enregistrer la solution.",
        ["predict_utility est l'endroit où les deux modèles doivent être <b>identiques</b> : même forme (P, K), même "
         "échelle, même encodage. L'écrire une seule fois rend toute divergence impossible.",
         "Les signatures attendues par evaluation.py sont respectées et même élargies sans rien casser : "
         "TwoClustersMIP(n_clusters=2, n_pieces=5) et HeuristicModel(n_clusters=3) fonctionnent, et chaque modèle "
         "accepte en plus epsilon, seed, time_limit et verbose avec des valeurs par défaut.",
         "Les attributs appris finissent par un tiret bas (uta_, labels_, fit_info_), convention scikit-learn : "
         "on voit d'un coup d'œil ce qui est fixé à la construction et ce qui est appris.",
         "time_limit vaut 300 s par défaut pour chaque modèle. evaluation.py n'impose aucune limite : sans elle, "
         "un MIP mal réglé bloquerait toute la notation. Le budget total reste ainsi sous 10 minutes."],
        ["Écrire un modèle se résume à : <i>X, Y = self._prepare_fit(X, Y)</i>, puis la méthode propre, puis "
         "<i>return self._set_solution(values=..., labels=..., **infos)</i>. Voir le § 5.",
         "labels_ garde l'affectation des paires d'apprentissage trouvée par le modèle (variables z du MIP, "
         "affectation finale de l'heuristique). fit_info_ garde les diagnostics (statut, objectif, itérations).",
         "Appeler predict_utility avant fit donne une erreur claire au lieu d'un None qui plante plus loin.",
         "Tant que fit n'est pas écrit, il lève NotImplementedError avec un message qui dit sur quelle branche le "
         "faire. evaluation.py échoue donc proprement sur master jusqu'à l'intégration des deux modèles."],
        "models.py : UTAClusterModel (_prepare_fit, _set_solution, _pair_differences, predict_utility, "
        "marginal_values, criteria_weights, describe).")

    s += decision(
        "D9", "Lire les métriques en connaissant leurs limites", BLUE,
        "On mesure exactement avec le code des enseignants (metrics.py), sans le modifier. Mais on interprète "
        "ClusterIntersection (ci) en sachant qu'il a un plafond qui dépend de la façon dont les paires ont été "
        "choisies, et on le rapporte toujours avec ce plafond.",
        ["ci passe par predict_cluster, qui attribue chaque paire au cluster de plus grande marge. Si une paire est "
         "préférée par plusieurs clusters, ce choix peut tomber à côté même avec les vraies fonctions.",
         "Mesure sur données synthétiques, avec les vraies fonctions : si les paires sont tirées au hasard, ci vaut "
         "environ 0,52 pour K = 2, guère mieux que le hasard, car 82 % des paires sont préférées par les deux "
         "clusters. Si les paires opposent les clusters (ce que montre le constat C2 pour nos données), ci vaut "
         "1,00 pour K = 2. Pour K = 3, il vaut 1,00 si chaque paire n'est préférée que par son cluster, mais "
         "0,675 si elle est seulement contestée par au moins un autre.",
         "Le sujet écrit « u<sub>k</sub>(x) ≥ u<sub>k</sub>(y) » mais metrics.py utilise une inégalité stricte. "
         "C'est le code qui note : on suit le code, d'où ε > 0 (D6)."],
        ["Un ci moyen sur dataset_10 n'est pas forcément un mauvais modèle : avant de conclure, comparer au plafond "
         "mesuré sur des données synthétiques de même forme.",
         "Ne jamais comparer deux modèles à nombres de clusters différents sur pe : plus de clusters, c'est "
         "mécaniquement plus de paires expliquées.",
         "Le rapport peut proposer d'autres métriques (le sujet l'encourage). Elles s'ajoutent dans "
         "experiments.evaluate pour profiter aux deux modèles."],
        "experiments.py : evaluate (pe, ci, min_margin_share). synthetic.py : options de sélection des paires.")

    # ------------------------------------------------------------ 4
    s += h1("4. Décisions d'ingénierie", PURPLE)

    s += decision(
        "E1", "Un fichier par responsabilité", PURPLE,
        "Le code commun vit dans des modules séparés de models.py. Chacun a un rôle unique et aucun ne dépend d'un "
        "solveur.",
        ["C'est la seule façon d'éviter les conflits git sur models.py (raison 3 du § 1) et de pouvoir tester chaque "
         "brique isolément.",
         "Un module sans solveur se teste partout, y compris en intégration continue et en session cloud sans "
         "licence Gurobi."],
        ["Où mettre une nouvelle fonction : voir le tableau ci-dessous. Une fonction utile aux deux modèles ne va "
         "jamais dans l'une des deux classes."],
        "Arborescence du socle :")
    s.append(data_table(
        ["Fichier", "Rôle", "Qui le modifie"],
        [["python/uta.py", "Mathématiques UTA : points de cassure, échelle, encodage, conversions, contrôles, "
                           "constantes ε et M", "Socle (pull request relue)"],
         ["python/models.py", "BaseModel (enseignants), UTAClusterModel (socle), TwoClustersMIP, HeuristicModel",
          "Chacun dans sa classe"],
         ["python/common.py", "Contrôle des paires, générateur aléatoire, chronomètre, logs", "Socle"],
         ["python/experiments.py", "Chargement, découpage identique à evaluation.py, mesure, journal des résultats, "
                                   "ligne de commande", "Socle et branche evaluation"],
         ["python/synthetic.py", "Données synthétiques à vérité connue", "Socle et branche evaluation"],
         ["python/diagnostics.py", "Mesures qui utilisent Z (jamais importé par un modèle)", "Tous"],
         ["python/plots.py", "Figures communes (fonctions marginales)", "Branche evaluation"],
         ["python/cars_data.py", "Paires de préférences des voitures", "Branche heuristique"],
         ["tests/", "Tests automatiques (pytest)", "Tous : un test par fonction ajoutée"],
         ["results/runs.csv", "Journal versionné des expériences", "Écrit par experiments.py"],
         ["0_socle_commun/ à 4_rapport_et_oral/", "Un dossier par partie : rapport PDF, scripts d'étude, résultats, "
          "figures et guide. Le code noté reste dans python/ (exigence de evaluation.py)", "Chacun dans le sien"]],
        [37 * mm, W - 37 * mm - 42 * mm, 42 * mm]))

    s += decision(
        "E2", "Reproductibilité : mêmes données, même graine, mêmes chiffres", PURPLE,
        "Chaque modèle a une graine (123 par défaut) et tire ses nombres aléatoires d'un générateur local "
        "(<i>self.rng_</i>), jamais de <i>np.random.seed</i>. Le découpage apprentissage et test de evaluation.py est "
        "reproduit à l'identique par <i>experiments.evaluation_split</i>.",
        ["evaluation.py fixe la graine globale de numpy juste avant son découpage. Un modèle qui toucherait à cet "
         "état global pourrait changer les paires de test d'un essai à l'autre. Un test vérifie que fit ne le "
         "modifie pas.",
         "Mesurer nos modèles sur exactement les mêmes 20 % que les enseignants évite les mauvaises surprises : le "
         "score affiché chez nous est celui qu'ils verront sur dataset_10.",
         "Un résultat qu'on ne peut pas refaire ne peut pas aller dans le rapport."],
        ["Le générateur est recréé au début de chaque fit : deux appels successifs donnent le même résultat.",
         "Les solveurs ont aussi une graine (paramètre Seed de Gurobi) : la régler à self.seed."],
        "common.py : make_rng. models.py : _prepare_fit. experiments.py : evaluation_split (testé contre le code "
        "de evaluation.py).")

    s += decision(
        "E3", "Dépendances : Gurobi seulement là où il sert", PURPLE,
        "models.py n'importe que numpy et le socle en tête de fichier. gurobipy est importé à l'intérieur de "
        "TwoClustersMIP.fit. Toute nouvelle librairie va dans config/env.yml et config/env_windows.yml.",
        ["evaluation.py importe models.py en entier. Un import de gurobipy en tête de fichier ferait échouer "
         "l'heuristique et les tests partout où la licence manque (intégration continue, session cloud).",
         "En session cloud, gurobipy n'a qu'une licence restreinte (2000 variables, 2000 contraintes) : assez pour "
         "tester le MIP sur 100 à 200 paires synthétiques, pas pour dataset_4 complet. Les gros essais se font sur "
         "le poste qui a la licence académique (Gurobi 13, à ne pas mettre à jour en 14).",
         "Les enseignants recréent l'environnement depuis env.yml : une librairie absente fait planter la notation."],
        ["pytest et reportlab ont été ajoutés aux deux fichiers d'environnement (outils de développement, sans "
         "effet sur la notation).",
         "L'heuristique gagnerait à ne pas dépendre de Gurobi (scipy et son solveur HiGHS suffisent pour des "
         "programmes linéaires), mais c'est un choix de la branche heuristique."],
        "models.py (en-tête), config/env.yml, config/env_windows.yml.")

    s += decision(
        "E4", "Un seul harnais de mesure, des résultats datés et signés", PURPLE,
        "Tous les chiffres du rapport sortent de <i>experiments.evaluate</i> ou <i>experiments.run_experiment</i>. "
        "Chaque expérience ajoute une ligne à <i>results/runs.csv</i> : date, commit git, jeu de données, "
        "hyperparamètres, temps de fit, métriques d'apprentissage et de test.",
        ["Si chacun mesure à sa façon, les chiffres du MIP et de l'heuristique ne sont pas comparables (découpage, "
         "définition d'une paire expliquée, chronométrage).",
         "Le journal permet de retrouver, au moment d'écrire le rapport, quel code a produit quel chiffre. Un "
         "« + » après le commit signale du code non commité au moment de la mesure.",
         "La ligne de commande évite les notebooks pour les résultats officiels : les notebooks restent pour "
         "explorer, les scripts pour produire."],
        ["Exemple : <i>python python/experiments.py --model heuristic --dataset dataset_10 --split evaluation</i>.",
         "La branche evaluation enrichit ce harnais (métriques en plus, tableaux, figures) au lieu d'en écrire un "
         "autre."],
        "experiments.py, results/runs.csv, results/README.md.")

    s += decision(
        "E5", "Des données synthétiques dont on connaît la vérité", PURPLE,
        "<i>synthetic.generate_pairs</i> tire K fonctions UTA au hasard (respectant D2 à D4), puis des paires "
        "équilibrées entre clusters. Par défaut, il ne garde que les paires « disputées » (le cluster qui l'émet et au "
        "moins un autre ne sont pas d'accord), ce qui reproduit le constat C2. Bruit, marge minimale et autres "
        "règles de sélection sont réglables.",
        ["Sur dataset_4 et dataset_10, on ne connaît que les clusters, pas les vraies fonctions. Ici on connaît tout : "
         "on peut vérifier qu'un modèle retrouve les fonctions, pas seulement les groupes.",
         "On peut fabriquer de petites instances qui tiennent dans la licence Gurobi restreinte, et des instances "
         "« nouvelles » qui imitent le jeu de test caché des enseignants.",
         "C'est aussi ce qui a permis de mesurer le plafond de ci (D9) et de montrer que la manière de choisir les "
         "paires change tout."],
        ["Chaque modèle se valide d'abord sur synthétique, puis sur dataset_4 ou dataset_10.",
         "plots.plot_marginals superpose fonctions apprises et vraies fonctions : la figure idéale du rapport pour "
         "montrer qu'un modèle « a compris »."],
        "synthetic.py (random_uta, generate_pairs, SELECTIONS). Ligne de commande : --dataset synthetic.")

    s += decision(
        "E6", "Des tests automatiques dès le premier jour", PURPLE,
        "41 tests pytest couvrent le socle. Ils tournent en deux secondes environ avec <i>python -m pytest</i> et "
        "à chaque push sur GitHub (intégration continue). Deux tests de contrat s'activent seuls dès que fit est "
        "écrit sur une branche.",
        ["Les conventions D1 à D9 ne valent que si le code les respecte réellement. Les tests le vérifient sur des "
         "exemples calculés à la main (interpolation, utilité additive) et sur des propriétés générales (poids "
         "positifs de somme 1, équivalence des deux paramétrages, D<sub>j</sub> · θ égal à la différence "
         "d'utilité).",
         "Le test de contrat vérifie ce que evaluation.py attend : un np.ndarray de forme (P, K), des utilités finies "
         "et dans [0, 1]. Une régression est vue avant la notation, pas pendant.",
         "Les tests n'ont besoin ni de Gurobi ni des données lourdes : ils se mettent en « skipped » si elles "
         "manquent."],
        ["Toute fonction ajoutée au socle vient avec son test. Un bug corrigé vient avec le test qui l'aurait "
         "attrapé.",
         "Sur un fork, l'intégration continue doit être activée une fois dans l'onglet Actions de GitHub."],
        "tests/test_uta.py, test_models_contract.py, test_experiments.py, test_synthetic.py. "
        "pyproject.toml (configuration), .github/workflows/tests.yml.")

    s += decision(
        "E7", "Règles git autour du socle", PURPLE,
        "Le socle a été développé sur la branche <b>socle-commun</b> puis intégré dans <b>master</b>. Les branches de "
        "travail partent de master. Toute modification ultérieure du socle passe par une pull request relue par un "
        "autre membre, tests verts.",
        ["Le socle est la seule partie dont tout le monde dépend. Une modification non concertée (changer la "
         "normalisation, l'ordre des colonnes de D) casserait silencieusement le travail des deux autres.",
         "Partir tous du même point évite d'avoir à réconcilier trois versions du code commun plus tard."],
        ["Branche heuristique, déjà créée avant le socle : y faire <i>git merge master</i> avant de continuer.",
         "Branches mip et evaluation : les créer depuis master (<i>git switch -c mip master</i>).",
         "Chacun reste dans sa classe de models.py et ne reformate pas le reste du fichier."],
        "docs/notes/organisation.md (règles complètes), CLAUDE.md (résumé des conventions).")

    # ------------------------------------------------------------ 5
    s += h1("5. Mode d'emploi", GREEN)
    s += h2("Écrire fit dans un des deux modèles")
    s.append(P("La structure est la même pour le MIP et l'heuristique. Seul le cœur (la résolution) change. "
               "Exemple de squelette, sans la méthode elle-même :"))
    s.append(code_box('''
def fit(self, X, Y):
    X, Y = self._prepare_fit(X, Y)          # controles, echelle des criteres, self.rng_
    D = self._pair_differences(X, Y)        # (P, n*(L+1)) : u_k(x_j) - u_k(y_j) = D[j] @ theta_k
    eps, M = self.epsilon, big_m(self.epsilon)
    # ... methode propre au modele : trouver theta (K, n*(L+1)) et l'affectation des paires ...
    values = theta.reshape(self.n_clusters, X.shape[1], self.n_pieces + 1)
    return self._set_solution(values=values, labels=assignment, status=..., objective=...)
'''))
    s.append(Spacer(1, 3))
    s.append(P("Avec le paramétrage par incréments, utiliser <i>self._pair_differences(X, Y, basis=\"increments\")</i>, "
               "de forme (P, n·L), puis <i>self._set_solution(increments=...)</i>. Les variables sont alors "
               "simplement positives et de somme 1 par cluster.", SMALL))

    s += h2("Mesurer, comparer, tracer")
    s.append(code_box('''
python -m pytest                       # tout le socle en quelques secondes
python python/diagnostics.py           # constats C3 a C5
python python/experiments.py --model mip --dataset synthetic --pairs 150 --clusters 2
python python/experiments.py --model mip --dataset dataset_4 --epsilon 1e-4
python python/experiments.py --model heuristic --dataset dataset_10 --split evaluation
python evaluation.py data              # le controle final des enseignants
'''))
    s.append(Spacer(1, 3))
    s.append(code_box('''
from experiments import load_dataset, run_experiment
from plots import plot_marginals
from synthetic import generate_pairs

X, Y, Z, truth = generate_pairs(200, 4, 2, seed=0)        # verite connue
row = run_experiment(model, X, Y, Z_train=Z, dataset="synthetic", note="premier essai")
plot_marginals(model, truth=truth, path="results/figures/essai.png")
print(model.describe())
'''))

    # ------------------------------------------------------------ 6
    s += h1("6. Orchestration de la suite", ORANGE)
    s.append(P("Le socle débloque les trois chantiers en parallèle. Voici l'ordre de marche proposé, pensé pour "
               "arriver à la séance du 18 janvier avec deux modèles qui tournent."))
    s.append(data_table(
        ["Quand", "MIP (branche mip)", "Heuristique (branche heuristique)", "Évaluation (branche evaluation)"],
        [["Semaine 1<br/>(19 au 27 déc.)",
          "Formulation écrite avec les notations du sujet, relue par les deux autres. fit sur 150 paires "
          "synthétiques en session cloud",
          "git merge master. Sous-problème d'un cluster sur synthétique, puis sur dataset_4 avec les vrais "
          "clusters (vérification seulement)",
          "Tableau de bord des résultats à partir de runs.csv. Squelette du rapport et section « conventions » "
          "reprise de ce document"],
         ["Semaine 2<br/>(28 déc. au 5 janv.)",
          "dataset_4 complet en local (licence académique). Réglage TimeLimit, MIPGap, IntFeasTol",
          "Boucle complète sur dataset_4 puis dataset_10, score sur les 20 % de test",
          "Plafonds de ci sur synthétique de même forme que nos jeux. Figures communes"],
         ["Semaines 3 et 4<br/>(6 au 17 janv.)",
          "Étude de ε sur la grille commune, recommandation, rédaction",
          "Voitures (type et carburant inclus), choix de K, interprétation des clusters",
          "Comparaison MIP contre heuristique sur dataset_4, intégration dans master, test depuis un clone neuf"],
         ["18 janvier", "Restitution croisée : chacun sait expliquer les trois parties", "", ""]],
        [25 * mm] + [(W - 25 * mm) / 3] * 3))

    s += h2("Points de contrôle")
    s += numbered([
        "<b>Avant de coder un modèle</b> : la formulation (MIP) ou l'algorithme (heuristique) est écrit et relu, avec "
        "les notations du § 3.",
        "<b>Avant chaque pull request vers master</b> : <i>python -m pytest</i> passe, le test de contrat de la classe "
        "concernée n'est plus « skipped », <i>python evaluation.py data</i> ne plante pas.",
        "<b>Avant de citer un chiffre</b> : il est dans results/runs.csv, avec un commit sans « + ».",
        "<b>Avant le rendu</b> : clone neuf, environnement recréé depuis env.yml, evaluation.py de bout en bout, aucune "
        "valeur propre à nos données dans le code.",
    ], color=ORANGE)

    s += h2("Risques identifiés et parades")
    s.append(data_table(
        ["Risque", "Parade prévue"],
        [["Le MIP ne termine pas sur dataset_4 (2000 paires, 4000 binaires)",
          "time_limit par défaut, M = 1 + ε (D7), solution partielle conservée. Tester tôt sur le vrai jeu"],
         [f"{EPS} trop grand rend des paires inexplicables", f"Défaut 10<super>-4</super> (D6), étude sur la grille, "
                                                             "diagnostic de marge maximale"],
         ["Les deux modèles divergent sur la façon de calculer une utilité",
          "Impossible par construction : un seul encodage et un seul predict_utility (D5, D8)"],
         ["Un ci décevant mal interprété", "Comparer au plafond mesuré sur synthétique (D9)"],
         ["Le jeu de test caché diffère du nôtre", "Échelle apprise et bornée (D2), contrôles d'entrée, tests sur "
                                                   "données synthétiques nouvelles"],
         ["Conflits git sur models.py", "Code commun hors des classes (E1), règles du § E7"],
         ["Licence Gurobi absente ou restreinte", "Import dans fit seulement (E3), tests sans Gurobi"]],
        [62 * mm, W - 62 * mm]))

    # ------------------------------------------------------------ annex
    s += h1("Annexe. Correspondance entre notations et code", MUTED)
    s.append(data_table(
        ["Sujet et rapport", "Code", "Forme ou valeur"],
        [["K, n, L, P", "n_clusters, n_criteria, n_pieces, len(X)", "entiers"],
         ["x<super>(j)</super> <font name='Sym'>≻</font> y<super>(j)</super>", "X[j], Y[j]", "(P, n)"],
         ["x<sub>i</sub><super>l</super>", "uta_.scale.breakpoints(L)[i, l]", "l / L sur [0, 1]"],
         [u(), "uta_.values[k, i, l] ou model.marginal_values", "(K, n, L+1)"],
         [f"{u()} − {u(x='x<sub>i</sub><super>l−1</super>')}", "uta_.increments[k, i, l−1]", "(K, n, L)"],
         [f"{u(x='x<sub>i</sub><super>L</super>')} (poids du critère)", "model.criteria_weights[k, i]",
          "(K, n), lignes de somme 1"],
         ["u<sub>k</sub>(x)", "model.predict_utility(X)[:, k]", "(P, K)"],
         ["D<sub>j</sub>", "model._pair_differences(X, Y)[j]", "n(L+1) colonnes"],
         [EPS, "model.epsilon", "10<super>-4</super> par défaut"],
         ["M", "big_m(epsilon)", f"1 + {EPS}"],
         ["affectation de la paire j", "model.labels_[j]", "(P,), après fit"],
         ["cluster prédit", "model.predict_cluster(X, Y)", "argmax de la marge"]],
        [48 * mm, 72 * mm, W - 120 * mm]))
    s.append(Spacer(1, 8))
    s.append(P("Ce document est généré par <i>0_socle_commun/build_socle.py</i>. Les chiffres cités viennent de "
               "<i>python/diagnostics.py</i> et des tests : si les données ou le socle changent, relancer les deux "
               "puis régénérer le PDF.", SMALL))
    return s


def main():
    doc = BaseDocTemplate(OUTPUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm,
                          bottomMargin=18 * mm, title="Socle commun", author="Équipe ORRA 2026-27")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(18 * mm, 18 * mm, W, A4[1] - 32 * mm, id="f",
                                                             leftPadding=0, rightPadding=0, topPadding=0,
                                                             bottomPadding=0)])])
    doc.build(story(), canvasmaker=make_canvas("Socle commun · Projet Decision Making 2026-27"))
    print("written", OUTPUT)


if __name__ == "__main__":
    main()
