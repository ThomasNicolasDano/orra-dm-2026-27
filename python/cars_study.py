"""HeuristicModel on the car preferences of choice-learn: choice of K, honest metrics, clusters.

Train and test are split BY CHOICE (the 5 pairs of a choice stay together). Two metrics on test:

1. pe, the official one: a pair is explained if at least one cluster prefers the chosen car.
2. choice accuracy: a choice is predicted if at least one cluster ranks the chosen car FIRST among
   the 6 (all 5 pairs of the choice explained by the same cluster). Much harder to inflate.

Both are compared with K random UTA functions: if random functions already score high, the
metric rewards the number of clusters, not what they learnt.
Results: results/cars_study.csv. Run from the repository root: python python/cars_study.py
"""

import csv
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cars_data import CUSTOMER_FEATURES, load_cars_pairs  # noqa: E402
from experiments import ROOT  # noqa: E402
from models import HeuristicModel  # noqa: E402
from synthetic import random_uta  # noqa: E402

CSV = os.path.join(ROOT, "results", "cars_study.csv")


def choice_metrics(Ux, Uy, choice_id):
    """(pe, choice accuracy) from utilities (P, K) of chosen and rejected cars."""
    explained = Ux - Uy > 0  # (P, K)
    pe = float(np.mean(explained.any(axis=1)))
    choices, inverse = np.unique(choice_id, return_inverse=True)
    all_pairs = np.ones((len(choices), Ux.shape[1]), dtype=bool)
    np.logical_and.at(all_pairs, inverse, explained)
    return pe, float(np.mean(all_pairs.any(axis=1)))


def split_by_choice(choice_id, seed=123, test_share=0.2):
    choices = np.unique(choice_id)
    np.random.default_rng(seed).shuffle(choices)
    test = np.isin(choice_id, choices[: int(len(choices) * test_share)])
    return ~test, test


def main():
    X, Y, meta = load_cars_pairs(include_categorical=True)
    names, cid = meta["feature_names"], meta["choice_id"]
    tr, te = split_by_choice(cid)
    rows, models = [], {}
    for K in (1, 2, 3, 4):
        model = HeuristicModel(n_clusters=K, n_init=3)
        t = time.time()
        model.fit(X[tr], Y[tr])
        pe, acc = choice_metrics(model.predict_utility(X[te]), model.predict_utility(Y[te]), cid[te])
        rand = [choice_metrics(f.utility(X[te]), f.utility(Y[te]), cid[te])
                for f in (random_uta(X.shape[1], K, 5, rng=np.random.default_rng(s)) for s in range(10))]
        rows.append(dict(K=K, test_pe=round(pe, 4), test_choice_acc=round(acc, 4),
                         random_pe=round(np.mean([r[0] for r in rand]), 4),
                         random_choice_acc=round(np.mean([r[1] for r in rand]), 4),
                         seconds=round(time.time() - t, 1)))
        models[K] = model
        print(rows[-1], flush=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # Interpretation for K = 3: criteria weights and customer profile of each cluster
    model = models[3]
    print("\nWeights of the criteria (K = 3):")
    order = np.argsort(-model.criteria_weights.max(axis=0))
    for i in order[:10]:
        print(f"  {names[i]:>18}: " + "  ".join(f"{w:.2f}" for w in model.criteria_weights[:, i]))
    # A training choice belongs to the cluster with the largest total margin over its 5 pairs
    margins = model.predict_utility(X[tr]) - model.predict_utility(Y[tr])
    choices, inverse = np.unique(cid[tr], return_inverse=True)
    total = np.zeros((len(choices), 3))
    np.add.at(total, inverse, margins)
    labels = np.argmax(total, axis=1)
    customer = meta["customer"][tr][np.unique(inverse, return_index=True)[1]]
    print("\nCustomer profile per cluster (share of choices, mean of", CUSTOMER_FEATURES, "):")
    for k in range(3):
        print(f"  cluster {k}: {np.mean(labels == k):.2f}  " +
              "  ".join(f"{v:.2f}" for v in customer[labels == k].mean(axis=0)))


if __name__ == "__main__":
    main()
