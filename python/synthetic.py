"""Synthetic preference pairs generated from K known UTA functions.

Why: on dataset_4 and dataset_10 we only know the true clusters Z, not the true utility
functions. Here we know everything, so we can check that a model recovers the functions, test
small instances that fit in the restricted Gurobi license (cloud sessions), and simulate the
"new test set of the same format" the teachers will use. Rationale in `0_socle_commun/Socle_commun.pdf`.
"""

import numpy as np

from uta import DEFAULT_N_PIECES, CriteriaScale, UTAFunctions, increments_to_values


def random_uta(n_criteria, n_clusters, n_pieces=DEFAULT_N_PIECES, concentration=1.0, rng=None):
    """Draw K random UTA functions satisfying the conventions (monotone, normalised).

    The n * L increments of each cluster are drawn from a Dirichlet distribution: small
    `concentration` gives a few dominant criteria, large gives balanced ones.

    Returns
    -------
    UTAFunctions
        values of shape (K, n, L + 1), scale [0, 1].
    """
    rng = rng if rng is not None else np.random.default_rng(0)
    increments = rng.dirichlet(np.full(n_criteria * n_pieces, concentration), size=n_clusters)
    increments = increments.reshape(n_clusters, n_criteria, n_pieces)
    return UTAFunctions(increments_to_values(increments), CriteriaScale.unit(n_criteria))


SELECTIONS = ("contested", "exclusive", "non_dominated", "all")


def generate_pairs(n_pairs, n_criteria, n_clusters, n_pieces=DEFAULT_N_PIECES, noise=0.0,
                   min_margin=0.0, concentration=1.0, selection="contested", seed=0):
    """Pairs X[j] > Y[j], each one stated by a cluster Z[j] with a known UTA function.

    For each pair: the clusters are balanced (like dataset_4 and dataset_10), two alternatives
    are drawn uniformly in [0, 1]^n and the one the cluster prefers is put first. Pairs are
    redrawn until they pass the `selection` rule. With `noise` > 0, a Gaussian noise of this
    standard deviation is added to the utility difference before ordering, so that some pairs
    contradict their own cluster.

    Selection rules:

    1. "contested" (default): the stating cluster and at least one other cluster disagree on
       the pair. This mimics the course datasets, where no pair is Pareto dominated and the
       mean difference X - Y of a cluster is opposite to the other clusters' one.
    2. "exclusive": the stating cluster is the only one to prefer X (same as "contested"
       when K = 2). Then the true functions reach a cluster intersection of 1.
    3. "non_dominated": no alternative dominates the other on every criterion.
    4. "all": no selection. Most pairs are then preferred by every cluster, and even the true
       functions get a cluster intersection close to chance (see the PDF, decision D9).

    Parameters
    ----------
    n_pairs, n_criteria, n_clusters, n_pieces: int
        P, n, K and L.
    noise: float
        Standard deviation of the noise on the utility difference.
    selection: str
        "contested", "exclusive", "non_dominated" or "all" (see above).
    min_margin: float
        Redraw pairs whose true utility difference is below this value (0: keep all).
    concentration: float
        Dirichlet concentration of the true functions (see random_uta).
    seed: int
        Seed of the generator.

    Returns
    -------
    X, Y: np.ndarray
        (P, n) preferred and unchosen alternatives.
    Z: np.ndarray
        (P,) cluster of each pair.
    truth: UTAFunctions
        The K true functions.
    """
    if selection not in SELECTIONS:
        raise ValueError(f"selection must be one of {SELECTIONS}")
    if selection in ("contested", "exclusive") and n_clusters < 2:
        selection = "non_dominated"
    rng = np.random.default_rng(seed)
    truth = random_uta(n_criteria, n_clusters, n_pieces, concentration, rng)
    Z = np.sort(np.arange(n_pairs) % n_clusters)
    A = np.empty((n_pairs, n_criteria))
    B = np.empty((n_pairs, n_criteria))
    todo = np.ones(n_pairs, dtype=bool)
    for _ in range(10_000):
        idx = np.flatnonzero(todo)
        A[idx] = rng.random((len(idx), n_criteria))
        B[idx] = rng.random((len(idx), n_criteria))
        todo[idx] = ~_accepted(truth, A[idx], B[idx], Z[idx], selection, min_margin)
        if not todo.any():
            break
    else:
        raise RuntimeError("could not draw enough pairs: relax selection or min_margin")
    rows = np.arange(n_pairs)
    diff = truth.utility(A)[rows, Z] - truth.utility(B)[rows, Z]
    diff = diff + noise * rng.standard_normal(n_pairs)
    a_first = (diff >= 0)[:, None]
    X = np.where(a_first, A, B)
    Y = np.where(a_first, B, A)
    order = rng.permutation(n_pairs)  # do not leave the clusters sorted
    return X[order], Y[order], Z[order], truth


def _accepted(truth, A, B, Z, selection, min_margin):
    """Boolean mask of the pairs (A[j], B[j]) that pass the selection rule."""
    rows = np.arange(len(Z))
    D = truth.utility(A) - truth.utility(B)  # (P, K)
    own = D[rows, Z]
    ok = np.abs(own) >= max(min_margin, 1e-12)
    if selection == "non_dominated":
        ok &= ~((A >= B).all(axis=1) | (A <= B).all(axis=1))
    elif selection == "contested":
        # at least one other cluster strictly prefers the other alternative
        ok &= ((D * np.sign(own)[:, None]) < 0).any(axis=1)
    elif selection == "exclusive":
        # every other cluster strictly prefers the other alternative
        others = np.ones_like(D, dtype=bool)
        others[rows, Z] = False
        ok &= np.where(others, D * np.sign(own)[:, None] < 0, True).all(axis=1)
    return ok
