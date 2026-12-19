"""Replays the construction of the heuristic, version by version, for the report.

Each version is the previous one plus one idea. The rejected ideas are here too. Z is used
ONLY to score (cluster_intersection), never to fit. Results: 2_heuristique/resultats/heuristic_study.csv,
figures: 2_heuristique/figures/. Run from the repository root (about 15 minutes):

    python 2_heuristique/etudes/heuristic_study.py
"""

import csv
import os
import sys
import time

import numpy as np
from scipy import sparse
from scipy.optimize import linprog

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "python"))

import metrics  # noqa: E402
from experiments import ROOT, evaluation_split, load_dataset  # noqa: E402
from heuristic import alternate, fit_cluster_lp, kmeans_directions, separability  # noqa: E402
from models import HeuristicModel  # noqa: E402
from synthetic import generate_pairs  # noqa: E402
from uta import DEFAULT_EPSILON, pair_differences  # noqa: E402

EPS = DEFAULT_EPSILON
FIG_DIR = os.path.join(ROOT, "2_heuristique", "figures")
CSV = os.path.join(ROOT, "2_heuristique", "resultats", "heuristic_study.csv")
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#9a9a9a"
CI = metrics.ClusterIntersection()


def scores(thetas, D, Z):
    margins = D @ np.asarray(thetas).T
    return float(np.mean((margins > 0).any(axis=1))), float(CI(np.argmax(margins, axis=1), Z))


# ------------------------------------------------------------------ rejected variants
def fit_soft_margin(D, nu=0.01):
    """Variant tried in V4: maximise the margin t, at most a share nu of pairs below it."""
    n, m = D.shape
    cost = np.concatenate([np.zeros(m), [-1.0], np.full(n, 1 / (nu * n))])
    A = sparse.hstack([sparse.csr_matrix(-D), sparse.csr_matrix(np.ones((n, 1))), -sparse.eye(n)]).tocsr()
    A_eq = sparse.csr_matrix(np.concatenate([np.ones(m), [0], np.zeros(n)])[None, :])
    res = linprog(cost, A_ub=A, b_ub=np.zeros(n), A_eq=A_eq, b_eq=[1], method="highs",
                  bounds=[(0, None)] * m + [(None, None)] + [(0, None)] * n)
    return res.x[:m]


def fit_discriminant(D_own, D_other):
    """Variant tried for K = 2: my pairs must be explained, the other group's pairs reversed."""
    A = np.vstack([D_own, -D_other])
    n, m = A.shape
    A_ub = sparse.hstack([sparse.csr_matrix(-A), -sparse.eye(n)]).tocsr()
    A_eq = sparse.csr_matrix(np.concatenate([np.ones(m), np.zeros(n)])[None, :])
    res = linprog(np.concatenate([np.zeros(m), np.ones(n)]), A_ub=A_ub, b_ub=np.full(n, -EPS),
                  A_eq=A_eq, b_eq=[1], bounds=(0, None), method="highs")
    return res.x[:m]


def alternate_with(fit, D, labels, K, max_iter=20, tol=1e-3, Z=None):
    """Same loop as heuristic.alternate, with any fitting function, and a trace of ci."""
    trace = []
    for _ in range(max_iter):
        thetas = np.array([fit(D[labels == k]) for k in range(K)])
        new = np.argmax(D @ thetas.T, axis=1)
        if Z is not None:
            trace.append(scores(thetas, D, Z))
        changed = np.mean(new != labels)
        labels = new
        if changed <= tol:
            break
    return np.array([fit(D[labels == k]) for k in range(K)]), labels, trace


def peeling(D, K):
    """Rejected track: fit one function on everything, remove what it explains, repeat."""
    rest, thetas = np.arange(len(D)), []
    for _ in range(K):
        theta = fit_cluster_lp(D[rest], EPS)
        thetas.append(theta)
        rest = rest[D[rest] @ theta <= 0]
        if len(rest) == 0:
            break
    return thetas + [thetas[-1]] * (K - len(thetas))


# ------------------------------------------------------------------ study
def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    rows, traces, crit = [], {}, {}

    def log(dataset, version, thetas, D, Z, tr, te, seconds, note=""):
        pe_tr, ci_tr = scores(thetas, D[tr], Z[tr])
        pe_te, ci_te = scores(thetas, D[te], Z[te])
        rows.append(dict(dataset=dataset, version=version, train_pe=round(pe_tr, 4), train_ci=round(ci_tr, 4),
                         test_pe=round(pe_te, 4), test_ci=round(ci_te, 4), seconds=round(seconds, 1), note=note))
        print(rows[-1], flush=True)

    for name, K in (("dataset_4", 2), ("dataset_10", 3)):
        X, Y, Z = load_dataset(name)
        tr, te = evaluation_split(len(X))
        D = pair_differences(X, Y, 5, basis="increments")
        Dtr, Xtr, Ytr, Ztr = D[tr], X[tr], Y[tr], Z[tr]

        t = time.time()
        log(name, "V0 une seule UTA", [fit_cluster_lp(Dtr, EPS)] * K, D, Z, tr, te, time.time() - t)

        t = time.time()
        lab = kmeans_directions(Xtr, Ytr, K, np.random.default_rng(0))
        log(name, "V1 k-means puis un LP par groupe",
            [fit_cluster_lp(Dtr[lab == k], EPS) for k in range(K)], D, Z, tr, te, time.time() - t,
            f"ci du k-means seul {CI(lab, Ztr):.3f}")

        t = time.time()
        thetas, _, trace = alternate_with(lambda d: fit_cluster_lp(d, EPS), Dtr, lab, K, Z=Ztr)
        log(name, "V2 alternance (init k-means)", thetas, D, Z, tr, te, time.time() - t)
        traces[(name, "k-means")] = trace

        t = time.time()
        rand = np.random.default_rng(0).integers(K, size=len(tr))
        thetas, _, trace = alternate_with(lambda d: fit_cluster_lp(d, EPS), Dtr, rand, K, Z=Ztr)
        log(name, "V2' alternance (init aléatoire)", thetas, D, Z, tr, te, time.time() - t, "piste écartée")
        traces[(name, "aléatoire")] = trace

        t = time.time()
        log(name, "Piste écartée : pelures", peeling(Dtr, K), D, Z, tr, te, time.time() - t)

        # V3: several restarts, what tells the good ones apart without Z?
        rng = np.random.default_rng(0)
        runs = []
        for _ in range(8 if name == "dataset_10" else 3):
            t = time.time()
            thetas, labels, _ = alternate(Dtr, kmeans_directions(Xtr, Ytr, K, rng), K, EPS)
            margins = np.sort(Dtr @ thetas.T, axis=1)
            runs.append(dict(thetas=thetas, score=separability(Dtr, labels, K), ci=CI(labels, Ztr),
                             gap=float(np.mean(margins[:, -1] - margins[:, -2])), seconds=time.time() - t))
        crit[name] = runs
        best = max(runs, key=lambda r: r["score"])
        log(name, f"V3 {len(runs)} départs, choix par séparabilité", best["thetas"], D, Z, tr, te,
            sum(r["seconds"] for r in runs))

        if K == 2:
            t = time.time()
            labels = lab.copy()
            for _ in range(20):
                thetas = np.array([fit_discriminant(Dtr[labels == k], Dtr[labels != k]) for k in range(K)])
                new = np.argmax(Dtr @ thetas.T, axis=1)
                if np.mean(new != labels) <= 1e-3:
                    break
                labels = new
            log(name, "Piste écartée : LP discriminant", thetas, D, Z, tr, te, time.time() - t)

        t = time.time()
        model = HeuristicModel(n_clusters=K).fit(Xtr, Ytr)
        log(name, "V5 finale : portefeuille + paires expliquées puis séparabilité",
            model.uta_.increments.reshape(K, -1), D, Z, tr, te, time.time() - t,
            f"{len(model.fit_info_['runs'])} départs")

        if name == "dataset_10":
            t = time.time()
            thetas, _, _ = alternate_with(fit_soft_margin, Dtr, lab, K)
            log(name, "Piste écartée : marge dans le LP", thetas, D, Z, tr, te, time.time() - t)

            sub = np.random.default_rng(0).choice(len(tr), 4000, replace=False)
            t = time.time()
            thetas, _, _ = alternate(Dtr[sub], kmeans_directions(Xtr[sub], Ytr[sub], K, rng), K, EPS)
            log(name, "Piste écartée : sous-échantillon 4000", thetas, D, Z, tr, te, time.time() - t)

        t = time.time()
        truth = [fit_cluster_lp(Dtr[Ztr == k], EPS) for k in range(K)]
        log(name, "Référence : vraie partition", truth, D, Z, tr, te, time.time() - t, "utilise Z, plafond")

    # Robustness on new synthetic data (2000 pairs, n = 4, K = 2, like dataset_4)
    synth = []
    for seed in range(6):
        X, Y, Z, _ = generate_pairs(2000, 4, 2, seed=seed)
        D = pair_differences(X, Y, 5, basis="increments")
        rng = np.random.default_rng(0)
        runs = [alternate(D, kmeans_directions(X, Y, 2, rng), 2, EPS) for _ in range(3)]
        best = max(runs, key=lambda r: separability(D, r[1], 2))
        final = HeuristicModel(n_clusters=2).fit(X, Y)
        synth.append((scores(best[0], D, Z)[1], float(CI(final.predict_cluster(X, Y), Z))))
        rows.append(dict(dataset=f"synthétique {seed}", version="V3 contre V5", train_pe="", train_ci="",
                         test_pe="", test_ci="", seconds="",
                         note=f"ci V3 {synth[-1][0]:.3f} ; ci V5 {synth[-1][1]:.3f}"))
        print(rows[-1], flush=True)

    with open(CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    figures(rows, traces, crit, synth)


def figures(rows, traces, crit, synth):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#888888", "axes.labelcolor": "#333333"})

    # 1. Convergence of the alternation, k-means vs random initialisation
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), sharey=True)
    for ax, name in zip(axes, ("dataset_4", "dataset_10")):
        for init, color in (("k-means", BLUE), ("aléatoire", ORANGE)):
            ci = [c for _, c in traces[(name, init)]]
            ax.plot(range(1, len(ci) + 1), ci, color=color, lw=2, marker="o", ms=4, label=f"init {init}")
        ax.set_title(name)
        ax.set_xlabel("itération")
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("ci (apprentissage)")
    axes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "convergence.png"), dpi=200)

    # 2. Which unsupervised score tells the good restarts apart (dataset_10)
    runs = crit["dataset_10"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), sharey=True)
    for ax, key, label, color in ((axes[0], "score", "séparabilité (marge du pire groupe)", BLUE),
                                  (axes[1], "gap", "écart moyen 1er / 2e cluster", GREY)):
        x = np.array([r[key] for r in runs])
        y = np.array([r["ci"] for r in runs])
        ax.scatter(x, y, s=36, color=color, edgecolor="white", linewidth=1.5, zorder=3)
        ax.set_xlabel(label)
        ax.set_title(f"corrélation avec ci : {np.corrcoef(x, y)[0, 1]:+.2f}")
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("ci (apprentissage)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "critere.png"), dpi=200)

    # 3. V3 (k-means restarts) against V5 (portfolio) on new synthetic data
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    x = np.arange(len(synth))
    ax.bar(x - 0.2, [a for a, _ in synth], width=0.36, color=GREY, label="V3 : départs k-means")
    ax.bar(x + 0.2, [b for _, b in synth], width=0.36, color=BLUE, label="V5 : portefeuille de départs")
    ax.set_xticks(x, [f"jeu {i}" for i in x])
    ax.set_ylabel("ci")
    ax.set_ylim(0.4, 1.0)
    ax.axhline(0.5, color="#bbbbbb", lw=1, ls="--")
    ax.legend(frameon=False, ncols=2, loc="upper left", bbox_to_anchor=(0, 1.18))
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "synthetique.png"), dpi=200)
    print("figures written in", FIG_DIR)


if __name__ == "__main__":
    main()
