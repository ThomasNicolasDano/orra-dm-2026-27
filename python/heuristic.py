"""Building blocks of HeuristicModel (branch `heuristique`).

The method, in one sentence: k-means where the "centre" of a cluster is a UTA function.

1. Initialise the clusters by k-means on the directions (X - Y) / ||X - Y||; when a k-means start
   repeats one already tried, by K random UTA functions (each pair goes to the one preferring it most).
2. Alternate: fit one UTA function per cluster with a linear program (LP), then give each pair
   to the cluster with the largest margin u_k(x) - u_k(y) (the rule of predict_cluster).
3. Restart from several initialisations and keep the run that explains the most training pairs,
   ties broken by separability: the margin of its least separable cluster (no ground truth used).

Why each step, and the methods we tried before: docs/heuristique/Heuristique.pdf.
All functions work on the encoded differences D (uta.pair_differences, basis "increments"):
u_k(x_j) - u_k(y_j) = D[j] @ theta_k, theta_k >= 0, sum(theta_k) = 1.
"""

import numpy as np
from scipy import sparse
from scipy.optimize import linprog


def fit_cluster_lp(D, epsilon):
    """One UTA function explaining as many pairs as possible: the UTA linear program.

    min sum_j s_j  s.t.  D[j] @ theta + s_j >= epsilon,  theta >= 0,  sum(theta) = 1,  s >= 0.

    Parameters
    ----------
    D: np.ndarray
        (P, m) encoded differences of the pairs of the cluster (increments basis).
    epsilon: float
        Required margin.

    Returns
    -------
    np.ndarray
        (m,) increments theta of the fitted function.
    """
    n_pairs, m = D.shape
    if n_pairs == 0:
        return np.full(m, 1.0 / m)
    cost = np.concatenate([np.zeros(m), np.ones(n_pairs)])
    A_ub = sparse.hstack([sparse.csr_matrix(-D), -sparse.eye(n_pairs)]).tocsr()
    A_eq = sparse.csr_matrix(np.concatenate([np.ones(m), np.zeros(n_pairs)])[None, :])
    res = linprog(cost, A_ub=A_ub, b_ub=np.full(n_pairs, -epsilon), A_eq=A_eq, b_eq=[1.0],
                  bounds=(0, None), method="highs")
    if res.status != 0:
        return np.full(m, 1.0 / m)
    return res.x[:m]


def max_margin(D):
    """Largest t such that one UTA function gives D[j] @ theta >= t on every pair.

    max t  s.t.  D theta >= t,  theta >= 0,  sum(theta) = 1. A large t means the pairs form a
    coherent group: one decision maker explains them all with room to spare.
    """
    n_pairs, m = D.shape
    if n_pairs == 0:
        return np.inf
    cost = np.zeros(m + 1)
    cost[-1] = -1.0
    A_ub = sparse.hstack([sparse.csr_matrix(-D), sparse.csr_matrix(np.ones((n_pairs, 1)))]).tocsr()
    A_eq = np.zeros((1, m + 1))
    A_eq[0, :m] = 1.0
    res = linprog(cost, A_ub=A_ub, b_ub=np.zeros(n_pairs), A_eq=A_eq, b_eq=[1.0],
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    return -res.fun if res.status == 0 else -np.inf


def separability(D, labels, n_clusters):
    """Score of a partition: margin of its least separable cluster (higher is better)."""
    return min(max_margin(D[labels == k]) for k in range(n_clusters))


def kmeans_directions(X, Y, n_clusters, rng, n_iter=50):
    """k-means on the unit directions of X - Y: pairs that improve the same criteria together."""
    F = X - Y
    F = F / np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-12)
    centres = F[rng.choice(len(F), n_clusters, replace=False)]
    for _ in range(n_iter):
        labels = np.argmax(F @ centres.T, axis=1)  # unit vectors: closest = largest dot product
        new = np.array([F[labels == k].mean(axis=0) if np.any(labels == k) else F[rng.integers(len(F))]
                        for k in range(n_clusters)])
        if np.allclose(new, centres):
            break
        centres = new
    return labels


def random_function_labels(D, n_clusters, rng, groups=None):
    """Assign each pair to the one of K random UTA functions that prefers it most.

    Very different from one start to the next (unlike k-means), which gives the selection by
    separability real alternatives to choose from.
    """
    thetas = rng.dirichlet(np.ones(D.shape[1]), size=n_clusters)
    return assign(D @ thetas.T, groups)


def assign(margins, groups=None):
    """Cluster of each pair: the largest margin, or, if pairs come in groups (the 5 pairs of one
    customer's choice), the cluster that explains the most pairs of the group (ties: total margin).
    All pairs of a group then share their cluster."""
    if groups is None:
        return np.argmax(margins, axis=1)
    score = (margins > 0) + 0.01 * margins
    _, inverse = np.unique(groups, return_inverse=True)
    total = np.zeros((inverse.max() + 1, margins.shape[1]))
    np.add.at(total, inverse, score)
    return np.argmax(total, axis=1)[inverse]


def alternate(D, labels, n_clusters, epsilon, max_iter=20, tol=1e-3, groups=None):
    """Alternate LP fits and reassignments until (almost) no pair changes cluster.

    Returns
    -------
    thetas: np.ndarray
        (K, m) increments of the K functions.
    labels: np.ndarray
        (P,) final assignment.
    n_iter: int
        Number of iterations done.
    """
    labels = labels.copy()
    for it in range(1, max_iter + 1):
        thetas = np.array([fit_cluster_lp(D[labels == k], epsilon) for k in range(n_clusters)])
        margins = D @ thetas.T
        new = assign(margins, groups)
        for k in range(n_clusters):  # an empty cluster takes the worst explained pairs
            if not np.any(new == k):
                worst = np.argsort(margins.max(axis=1))[: len(D) // (2 * n_clusters)]
                new[worst] = k
        changed = np.mean(new != labels)
        labels = new
        if changed <= tol:
            break
    thetas = np.array([fit_cluster_lp(D[labels == k], epsilon) for k in range(n_clusters)])
    return thetas, labels, it
