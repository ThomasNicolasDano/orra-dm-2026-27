"""Diagnostics of a dataset that use the ground truth Z. NEVER imported by a model.

They answer questions that shape the shared conventions (0_socle_commun/Socle_commun.pdf):

1. With the true clusters, can L pieces explain every pair, and with which largest margin?
   (choice of L and of epsilon)
2. Can a single UTA function explain everything? (is clustering needed at all)
3. How well can the TRUE functions score on cluster_intersection? (ceiling of the metric)

Run from the repository root: python python/diagnostics.py
"""

import os
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from experiments import load_dataset  # noqa: E402
from uta import pair_differences  # noqa: E402


def max_margin(X, Y, n_pieces):
    """Largest t such that one normalised monotone UTA function gives u(x) - u(y) >= t on all pairs.

    LP over the increments theta >= 0 with sum(theta) = 1: max t s.t. D theta >= t.
    t > 0 means every pair can be explained with any epsilon <= t; t < 0 means no function can.
    """
    D = pair_differences(X, Y, n_pieces, basis="increments")
    m = D.shape[1]
    cost = np.zeros(m + 1)
    cost[-1] = -1.0
    A_ub = np.hstack([-D, np.ones((len(D), 1))])
    A_eq = np.zeros((1, m + 1))
    A_eq[0, :m] = 1.0
    res = linprog(cost, A_ub=A_ub, b_ub=np.zeros(len(D)), A_eq=A_eq, b_eq=[1.0],
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    return -res.fun


def main():
    for name in ("dataset_4", "dataset_10"):
        try:
            X, Y, Z = load_dataset(name)
        except FileNotFoundError as error:
            print(error)
            continue
        print(f"{name}: P={len(X)}, n={X.shape[1]}, K={len(np.unique(Z))}")
        for n_pieces in (1, 2, 3, 4, 5, 6, 8, 10):
            margins = [max_margin(X[Z == k], Y[Z == k], n_pieces) for k in np.unique(Z)]
            print(f"  L={n_pieces:>2}  max margin per true cluster: "
                  + "  ".join(f"{m:+.5f}" for m in margins))
        print(f"  one UTA for all pairs (L=5): max margin {max_margin(X, Y, 5):+.5f}")


if __name__ == "__main__":
    main()
