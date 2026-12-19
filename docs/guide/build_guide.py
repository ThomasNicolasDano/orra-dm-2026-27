"""Generate docs/guide/Guide_du_projet.pdf (project guide, 3 pages A4).

Requires reportlab (pip install reportlab) and the Segoe UI fonts (Windows).
Usage: python docs/guide/build_guide.py [path to a folder containing reportlab]
"""

import os
import sys

if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Guide_du_projet.pdf")

# ---------------------------------------------------------------- fonts
FONTS = r"C:\Windows\Fonts" + "\\"
pdfmetrics.registerFont(TTFont("Seg", FONTS + "segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Seg-B", FONTS + "segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("Seg-I", FONTS + "segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("Seg-BI", FONTS + "segoeuiz.ttf"))
pdfmetrics.registerFontFamily("Seg", normal="Seg", bold="Seg-B", italic="Seg-I", boldItalic="Seg-BI")
pdfmetrics.registerFont(TTFont("Sym", FONTS + "seguisym.ttf"))  # empty check boxes

# ---------------------------------------------------------------- palette
NAVY = colors.HexColor("#1B2A41")
INK = colors.HexColor("#243040")
MUTED = colors.HexColor("#5F6F81")
PAPER = colors.HexColor("#F4F7FB")
LINE = colors.HexColor("#D6DDE6")
TEAL = colors.HexColor("#2A9D8F")
C_MIP = colors.HexColor("#2F6FB3")
C_HEU = colors.HexColor("#DE7A22")
C_EVA = colors.HexColor("#2E9E6B")
WHITE = colors.white


def hexs(c):
    return "#" + c.hexval()[2:]


# ---------------------------------------------------------------- styles
def style(name, **kw):
    base = dict(fontName="Seg", fontSize=9.4, leading=13.2, textColor=INK, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


BODY = style("body")
SMALL = style("small", fontSize=8.4, leading=11.6, textColor=MUTED)
H1 = style("h1", fontName="Seg-B", fontSize=14, leading=18, textColor=NAVY, spaceBefore=11, spaceAfter=3)
CELL = style("cell", fontSize=8.9, leading=12.2)
CELLB = style("cellb", fontName="Seg-B", fontSize=8.9, leading=12.2)
CELLH = style("cellh", fontName="Seg-B", fontSize=8.6, leading=11.5, textColor=WHITE)
STEP = style("step", fontSize=8.9, leading=12.3, leftIndent=11, firstLineIndent=-11, spaceAfter=1.6)
LABEL = style("label", fontName="Seg-B", fontSize=7.8, leading=10, textColor=MUTED, spaceBefore=4, spaceAfter=1.5)
TITLE = style("title", fontName="Seg-B", fontSize=27, leading=31, textColor=WHITE)
SUB = style("sub", fontSize=12.5, leading=16, textColor=colors.HexColor("#CFE3F2"))
META = style("meta", fontSize=8.6, leading=11, textColor=colors.HexColor("#9FB4C7"))
CARDT = style("cardt", fontName="Seg-B", fontSize=11.4, leading=14.5, textColor=NAVY)
FORMULA = style("formula", fontName="Seg-I", fontSize=10.6, leading=15, textColor=NAVY)

W = A4[0] - 36 * mm  # usable width


def P(text, st=BODY):
    return Paragraph(text, st)


def steps(items):
    return [P(f"<font name='Seg-B' color='{hexs(MUTED)}'>{i}.</font>&nbsp; {t}", STEP) for i, t in enumerate(items, 1)]


def rule(color=LINE, thickness=0.6):
    t = Table([[""]], colWidths=[W], rowHeights=[thickness])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def h1(text, color=TEAL):
    return [P(text, H1), rule(color, 1.4), Spacer(1, 5)]


def banner():
    inner = Table([[P("Projet ORRA", TITLE)],
                   [P("Clustering et modélisation des préférences clients", SUB)],
                   [Spacer(1, 4)],
                   [P("Decision Making · CentraleSupélec 2026-27 · Guide de projet · version du 18 décembre 2026", META)]],
                  colWidths=[W - 16 * mm])
    inner.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    outer = Table([[inner], [""]], colWidths=[W], rowHeights=[None, 3.2 * mm])
    outer.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (0, 1), (-1, 1), TEAL),
                               ("LEFTPADDING", (0, 0), (-1, 0), 8 * mm), ("TOPPADDING", (0, 0), (-1, 0), 7 * mm),
                               ("BOTTOMPADDING", (0, 0), (-1, 0), 6 * mm), ("LEFTPADDING", (0, 1), (-1, 1), 0),
                               ("TOPPADDING", (0, 1), (-1, 1), 0), ("BOTTOMPADDING", (0, 1), (-1, 1), 0)]))
    return outer


def box(flowables, bg=PAPER, border=LINE, pad=7):
    t = Table([[flowables]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.6, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), pad + 2), ("RIGHTPADDING", (0, 0), (-1, -1), pad + 2),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return t


def three_cards(cards):
    gap = 4 * mm
    cw = (W - 2 * gap) / 3
    cells, styles_ = [], []
    row = []
    for i, (num, color, title, text) in enumerate(cards):
        content = [P(f"<font color='{hexs(color)}' name='Seg-B' size='19'>{num}</font>", style("n", leading=22)),
                   P(title, style("ct", fontName="Seg-B", fontSize=10.2, leading=13, textColor=NAVY, spaceBefore=1)),
                   Spacer(1, 2), P(text, style("cc", fontSize=8.7, leading=12))]
        row.append(content)
        if i < 2:
            row.append("")
    t = Table([row], colWidths=[cw, gap, cw, gap, cw])
    ts = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
          ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
    for idx, (num, color, _, _) in zip((0, 2, 4), cards):
        ts += [("BACKGROUND", (idx, 0), (idx, 0), PAPER), ("LINEABOVE", (idx, 0), (idx, 0), 3, color),
               ("LEFTPADDING", (idx, 0), (idx, 0), 8), ("RIGHTPADDING", (idx, 0), (idx, 0), 8),
               ("TOPPADDING", (idx, 0), (idx, 0), 6), ("BOTTOMPADDING", (idx, 0), (idx, 0), 8)]
    t.setStyle(TableStyle(ts))
    return t


def data_table(header, rows, widths):
    data = [[P(h, CELLH) for h in header]] + [[P(c, CELL if j else CELLB) for j, c in enumerate(r)] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def role_card(num, color, name, tagline, deliverable, step_list, watch):
    head = Table([[P(f"<font color='white' name='Seg-B' size='14'>{num}</font>", style("rn", alignment=1, leading=16)),
                   [P(name, CARDT), P(tagline, SMALL)]]], colWidths=[11 * mm, W - 11 * mm - 6 * mm])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                              ("LEFTPADDING", (1, 0), (1, 0), 8)]))
    body = [head, Spacer(1, 3), P("LIVRABLE", LABEL), P(deliverable, CELL), P("ÉTAPES", LABEL)] + steps(step_list) + \
           [P("POINT DE VIGILANCE", LABEL), P(watch, CELL)]
    t = Table([["", body]], colWidths=[2.2 * mm, W - 2.2 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), PAPER),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 9),
                           ("TOPPADDING", (1, 0), (1, 0), 6), ("BOTTOMPADDING", (1, 0), (1, 0), 7),
                           ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return t


# ---------------------------------------------------------------- page furniture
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
            self.setFont("Seg", 7.8)
            self.setFillColor(MUTED)
            self.drawString(18 * mm, 10 * mm, "Projet ORRA 2026-27 · Guide de projet")
            self.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{self._pageNumber} / {total}")
            self.setStrokeColor(LINE)
            self.setLineWidth(0.5)
            self.line(18 * mm, 13.5 * mm, A4[0] - 18 * mm, 13.5 * mm)
            super().showPage()
        super().save()


# ---------------------------------------------------------------- content
def build():
    s = []
    s.append(banner())
    s.append(Spacer(1, 4))

    # ---- 1. Le sujet
    s += h1("1. Le sujet en bref")
    s.append(P("Un distributeur observe des <b>préférences</b> : un client a préféré l'alternative <b>x</b> à l'alternative "
               "<b>y</b>. Il ne sait pas qui est le client. À partir de ces seules paires, il faut deux choses : "
               "<b>regrouper</b> les préférences en <i>K</i> clusters de décideurs qui raisonnent de la même façon, et "
               "<b>apprendre pour chaque cluster</b> une fonction d'utilité UTA, simple et lisible, qui permet de classer "
               "toutes les alternatives."))
    s.append(Spacer(1, 5))
    s.append(box([
        P("u<sub>k</sub>(x) = Σ<sub>i</sub> u<sub>i</sub><super>k</super>(x<sub>i</sub>)"
          "&nbsp;&nbsp;&nbsp;chaque u<sub>i</sub><super>k</super> est affine par morceaux (L pièces), croissante, normalisée", FORMULA),
        Spacer(1, 3),
        P("Chaque paire j doit être <b>expliquée par au moins un cluster</b> : il existe k tel que "
          "u<sub>k</sub>(x<super>(j)</super>) &gt; u<sub>k</sub>(y<super>(j)</super>) + ε. "
          f"<font color='{hexs(MUTED)}'>Notations imposées par le sujet : K clusters, n critères, L pièces, P paires.</font>", CELL),
    ]))

    s += h1("2. Les trois exercices, et qui s'en occupe")
    s.append(three_cards([
        ("1", C_MIP, "MIP exact",
         "Écrire puis coder un programme en nombres entiers qui fait le <b>clustering et l'apprentissage UTA</b> en une seule "
         "fois. Classe <b>TwoClustersMIP</b>, testée sur dataset_4."),
        ("2", C_HEU, "Heuristique",
         "Une méthode qui <b>passe à l'échelle</b> (milliers de paires), puis appliquée aux données voitures. "
         "Classe <b>HeuristicModel</b>, testée sur dataset_10."),
        ("3", C_EVA, "Évaluation et rendu",
         "Garantir que tout tourne, <b>comparer</b> les deux modèles, analyser les voitures et assembler le "
         "<b>rapport</b> et les slides pour l'oral."),
    ]))

    s += h1("3. Les données")
    s.append(data_table(
        ["Jeu", "Paires", "Critères", "Clusters", "À savoir"],
        [["dataset_4", "2000", "4", "2", "Le sujet annonce 400 paires, il y en a 2000 : 4000 variables binaires dans le MIP"],
         ["dataset_10", "40 002", "10", "3", "Pour l'heuristique. 20 % sont gardées pour le test"],
         ["Voitures", "23 270", "9 + type, carburant", "à choisir", "4654 choix parmi 6 voitures. Pas de vérité terrain Z"]],
        [24 * mm, 17 * mm, 27 * mm, 18 * mm, W - 86 * mm]))

    s += h1("4. Comment on sera noté")
    s.append(P(f"Les enseignants lancent <b>python evaluation.py data</b> sur un <b>nouveau jeu</b> de même format que dataset_4 "
               f"et dataset_10, puis écoutent l'oral. Deux métriques : <b>pe</b>, la part de paires expliquées par au moins un "
               f"cluster, et <b>ci</b>, la ressemblance des clusters trouvés avec la vérité (indice de Rand). "
               f"Livrables : <b>code</b> propre dans <i>models.py</i> (librairies ajoutées à <i>env.yml</i>), "
               f"<b>rapport</b> (variables, contraintes et objectif du MIP, démarche, pistes abandonnées) et <b>oral</b>."))

    s += h1("Pour aller plus loin")
    s.append(P("Tout est dans le dépôt, dossier <i>docs/notes/</i> : <b>installation.md</b> (poste Windows et licence Gurobi), "
               "<b>organisation.md</b> (branches et règles git), <b>constats_donnees.md</b> (ce qu'on a mesuré sur les données), "
               "<b>slides_cours.md</b> (le cours UTA) et <b>synthese_documents.md</b> (sujet et article de 1982). "
               "Le travail de chaque partie est dans son dossier à la racine (<i>0_socle_commun/</i> à "
               "<i>4_rapport_et_oral/</i>).", CELL))

    s.append(PageBreak())

    # ---- 5. Conventions communes
    s += h1("5. À figer ensemble avant de coder")
    s.append(P("Les deux modèles ont besoin du même code UTA. Sans accord, on obtient deux échelles d'utilité et une "
               "comparaison MIP contre heuristique illisible. <b>Cinq minutes, par écrit, avant d'écrire du code :</b>"))
    s.append(Spacer(1, 4))
    s.append(data_table(
        ["Décision", "Proposition"],
        [["Points de cassure", "L pièces égales sur [0, 1] : x<sub>i</sub><super>l</super> = l / L (les données sont déjà normalisées)"],
         ["Normalisation", "u<sub>i</sub><super>k</super>(0) = 0 et Σ<sub>i</sub> u<sub>i</sub><super>k</super>(1) = 1 : "
                           "les utilités vivent dans [0, 1] et sont comparables d'un cluster à l'autre"],
         ["Marge ε", "ε ≈ 10<super>-3</super> comme point de départ, puis étudier plusieurs valeurs (le sujet le demande)"],
         ["Constante big-M", "M = 1 + ε suffit grâce à la normalisation. Un M à 1000 « par sécurité » rend le MIP insoluble"],
         ["Interface", "<b>fit(X, Y)</b> et <b>predict_utility(X)</b> de forme (n_échantillons, n_clusters). Rien d'autre à partager"]],
        [34 * mm, W - 34 * mm]))
    s.append(Spacer(1, 4))
    s.append(P(f"<b>Option recommandée :</b> un petit module partagé <i>python/uta.py</i> (points de cassure, interpolation, "
               f"contraintes de monotonie et de normalisation, sans solveur), figé dès le premier jour. Zéro duplication, "
               f"utilités comparables par construction. S'il n'est pas prêt à temps, chacun code sa version <b>avec ces "
               f"mêmes conventions</b>.", BODY))

    s += h1("6. Les trois rôles")
    s.append(KeepTogether(role_card(
        "1", C_MIP, "MIP", "Branche mip · TwoClustersMIP · jeu de référence : dataset_4",
        "Un MIP exact qui trouve clusters et fonctions d'utilité, et la section « formulation » du rapport.",
        ["Écrire la formulation avec les notations du sujet : variables u<sub>i</sub><super>k</super>(x<sub>i</sub><super>l</super>) ≥ 0, "
         "binaires δ<sub>jk</sub>, monotonie, normalisation, "
         "u<sub>k</sub>(x<super>(j)</super>) − u<sub>k</sub>(y<super>(j)</super>) ≥ ε − M(1 − δ<sub>jk</sub>) et Σ<sub>k</sub> δ<sub>jk</sub> ≥ 1. Choisir l'objectif.",
         "Coder <b>fit</b> et <b>predict_utility</b> avec gurobipy, en s'appuyant sur le module UTA commun.",
         "Valider sur dataset_4 : pe attendu égal à 1,0 (indication du notebook fourni), ci mesuré avec la vérité Z.",
         "Étudier ε (plusieurs valeurs, interprétation) et le temps de résolution, puis <b>recommander une valeur</b>.",
         "Rédiger la formulation : variables, contraintes, objectif, sans ambiguïté."],
        "Dès le début, tester la vitesse sur dataset_4 complet (4000 binaires). Prévoir une limite de temps et un écart MIPGap acceptable.")))
    s.append(Spacer(1, 6))
    s.append(KeepTogether(role_card(
        "2", C_HEU, "Heuristique", "Branche heuristique · HeuristicModel · jeux : dataset_10 et voitures",
        "Une méthode rapide, interprétable, qui généralise, et sa description dans le rapport.",
        ["Alternance : initialiser les clusters (k-means sur X − Y), ajuster une fonction UTA par cluster par programme linéaire, "
         "réaffecter chaque paire au cluster qui l'explique le mieux, répéter. Plusieurs initialisations.",
         "Écrire <b>predict_utility</b> avec des utilités sur la même échelle pour tous les clusters.",
         "Tester sur dataset_10 (3 clusters) : pe, ci, temps de calcul, et score sur les 20 % de test.",
         "Régler le nombre d'initialisations, le critère d'arrêt et L.",
         "Voitures : utiliser aussi type et carburant, qui font passer de 80 % de paires explicables à bien plus."],
        "La qualité se mesure sur le jeu de test, pas sur l'apprentissage. Pour les voitures, séparer apprentissage et test par choix, pas par paire.")))

    s.append(PageBreak())
    s.append(KeepTogether(role_card(
        "3", C_EVA, "Évaluation", "Branche evaluation · evaluation.py, voitures, comparaison, rapport",
        "Un pipeline qui tourne tous les jours, les figures et l'analyse voitures, le rapport et les slides assemblés.",
        ["Faire tourner <b>python evaluation.py data</b> chaque jour avec les modèles en l'état, même incomplets, et signaler ce qui casse.",
         "Chargement des voitures : <i>python/cars_data.py</i> existe déjà (23 270 paires). Valider, et fixer le découpage apprentissage et test par choix.",
         "Outils : tracé des fonctions marginales de chaque cluster, comparaison MIP contre heuristique sur dataset_4 (pe, ci, temps).",
         "Analyse voitures : choisir K, interpréter les clusters avec les attributs clients (college, hsg2, coml5) et les critères dominants.",
         "Assembler le rapport et les slides, uniformiser les notations avec le sujet."],
        "C'est le rôle le plus exposé : la seule chose exécutée pour vous noter est evaluation.py. Ce n'est pas le rôle léger.")))

    # ---- 7. Calendrier
    s += h1("7. Calendrier")
    s.append(data_table(
        ["Période", "Objectif", "Livrable attendu"],
        [["18 décembre<br/>(séance 1)", "Formulation MIP écrite ensemble. Postes prêts : Gurobi, données, evaluation.py",
          "Conventions écrites. Modèles vides qui s'exécutent"],
         ["19 déc. → 5 janvier", "Chacun avance sur sa branche",
          "MIP sur dataset_4, heuristique sur dataset_10, pipeline d'évaluation et chargement voitures"],
         ["5 → 17 janvier", "Comparaison MIP contre heuristique sur dataset_4, rédaction du rapport",
          "Rapport complet en brouillon, figures, tests à froid"],
         ["18 janvier<br/>(séance 2)", "Analyse voitures, slides, <b>30 min de restitution croisée</b>",
          "Rendu prêt. Chacun sait expliquer les trois parties"]],
        [30 * mm, 78 * mm, W - 108 * mm]))
    s.append(Spacer(1, 3))
    s.append(P("Le jalon dur : arriver le <b>18 janvier avec les deux modèles qui tournent</b>, pour que la séance serve à "
               "l'analyse et au rapport, pas au débogage. La date de l'oral n'est pas encore annoncée (Edunao).", SMALL))

    # ---- 8. Checklist
    s += h1("8. Check avant le rendu")
    items = [
        "<b>python evaluation.py data</b> passe de bout en bout sur un clone neuf, avec un environnement recréé",
        "Les deux classes sont dans <i>models.py</i>, les nouvelles librairies dans <i>config/env.yml</i>",
        "Le code ne contient aucune valeur propre à nos données (le jeu de test est nouveau)",
        "Le rapport pose variables, contraintes et objectif du MIP avec <b>les notations du sujet</b>",
        "ε est étudié, interprété, et une valeur est recommandée",
        "MIP et heuristique sont comparés sur dataset_4 : qualité contre temps de calcul",
        "Les voitures sont analysées et les clusters interprétés, avec figures lisibles",
        "Les pistes abandonnées sont dans le rapport (le sujet le valorise)",
        "Chacun sait présenter les trois parties à l'oral, y compris celle des autres",
        "Aucun PDF du cours dans le dépôt public",
    ]
    check = style("check", fontSize=8.9, leading=12.2, leftIndent=13, firstLineIndent=-13)
    cells = [[P("<font name='Sym' color='%s' size='10'>\u2610</font>&nbsp; %s" % (hexs(TEAL), t), check)] for t in items]
    half = (len(cells) + 1) // 2
    rows = [[cells[i][0], cells[i + half][0] if i + half < len(cells) else ""] for i in range(half)]
    t = Table(rows, colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    s.append(t)

    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm, bottomMargin=18 * mm,
                          title="Projet ORRA : guide de projet", author="Équipe ORRA 2026-27")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(18 * mm, 18 * mm, W, A4[1] - 32 * mm, id="f", leftPadding=0,
                                                              rightPadding=0, topPadding=0, bottomPadding=0)])])
    doc.build(s, canvasmaker=Numbered)
    print("written", OUT)


if __name__ == "__main__":
    build()
