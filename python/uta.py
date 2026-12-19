"""Shared UTA toolkit: piecewise linear marginal utilities, without any solver.

This module is the single source of truth for everything both models (TwoClustersMIP and
HeuristicModel) must compute in the same way. The rationale of each convention is written in
`0_socle_commun/Socle_commun.pdf`. Notations follow the project statement:

    K clusters (index k), n criteria (index i), L pieces (index l), P pairs (index j).
    x_i^0 < x_i^1 < ... < x_i^L are the breakpoints of criterion i.
    u_i^k(x_i^l) is the value of the marginal utility of criterion i, cluster k, at breakpoint l.
    u_k(x) = sum_i u_i^k(x_i) is the utility of alternative x for cluster k.

Conventions (decided once for the whole project):

1. Breakpoints: L equal pieces on the scale of each criterion. With data in [0, 1], x_i^l = l / L.
2. Normalisation, for every cluster k: u_i^k(x_i^0) = 0 for all i and sum_i u_i^k(x_i^L) = 1.
   All utilities are therefore in [0, 1] and comparable between clusters.
3. Monotonicity: u_i^k(x_i^{l+1}) >= u_i^k(x_i^l) (higher is better on every criterion).
4. Canonical parameters: an array `values` of shape (K, n, L + 1) holding u_i^k(x_i^l).
   Equivalent parametrisation: `increments` of shape (K, n, L), increments[k, i, l-1] =
   u_i^k(x_i^l) - u_i^k(x_i^{l-1}). Monotonicity becomes increments >= 0, normalisation becomes
   increments.sum() == 1 per cluster.
5. Encoding: u_k(x) is LINEAR in the parameters. `interpolation_weights(x)` gives the weights w
   such that u_k(x) = sum_{i,l} w[i, l] * values[k, i, l]. `piece_fractions(x)` gives the
   fractions f such that u_k(x) = sum_{i,l} f[i, l] * increments[k, i, l].
6. Margin epsilon: a pair x > y is explained by cluster k when u_k(x) - u_k(y) >= epsilon.
   Default 1e-4: with the TRUE clusters and L = 5, the largest margin reachable on every pair
   is only 9.9e-4 on dataset_4 (2.4e-3 on dataset_10), so 1e-3 is already too large, while
   epsilon must stay far above solver tolerances (~1e-6). Big-M for the MIP:
   big_m(epsilon) = 1 + epsilon, valid thanks to point 2.
"""

from dataclasses import dataclass

import numpy as np

DEFAULT_N_PIECES = 5
DEFAULT_EPSILON = 1e-4
DEFAULT_SEED = 123

# Grid of epsilon values shared by every epsilon study, so that MIP and heuristic results
# can be put in the same table. It brackets the largest feasible margin measured on the data
# (about 1e-3): below it every pair can be explained, above it some pairs cannot.
EPSILON_GRID = (0.0, 1e-5, 1e-4, 5e-4, 1e-3, 5e-3, 1e-2)

# Numerical tolerance used to check monotonicity and normalisation of solver outputs.
TOLERANCE = 1e-6


def big_m(epsilon=DEFAULT_EPSILON):
    """Smallest valid big-M for the constraint u_k(x) - u_k(y) >= epsilon - M (1 - z_jk).

    Utilities are in [0, 1] (normalisation), so u_k(x) - u_k(y) >= -1. The constraint must be
    inactive when z_jk = 0, that is epsilon - M <= -1, hence M = 1 + epsilon.

    Parameters
    ----------
    epsilon: float
        Margin required for a pair to be explained.

    Returns
    -------
    float
        1 + epsilon.
    """
    return 1.0 + float(epsilon)


def breakpoints(n_pieces=DEFAULT_N_PIECES, lower=0.0, upper=1.0):
    """Equally spaced breakpoints x^0 < ... < x^L of one criterion.

    Parameters
    ----------
    n_pieces: int
        Number of pieces L.
    lower, upper: float
        Bounds of the criterion scale.

    Returns
    -------
    np.ndarray
        (L + 1,) breakpoints.
    """
    return np.linspace(lower, upper, n_pieces + 1)


@dataclass
class CriteriaScale:
    """Affine map from the raw scale of each criterion to [0, 1].

    The breakpoints are equally spaced on [lower_i, upper_i]. The scale is learnt in `fit` with
    `from_pairs`: it always contains [0, 1] (so that our [0, 1] datasets keep the exact
    breakpoints l / L) and is widened if the training data goes beyond. At prediction time,
    values outside the scale are clipped: a monotone utility stays constant beyond its range.

    Attributes
    ----------
    lower: np.ndarray
        (n,) lower bound of each criterion.
    upper: np.ndarray
        (n,) upper bound of each criterion.
    """

    lower: np.ndarray
    upper: np.ndarray

    @classmethod
    def unit(cls, n_criteria):
        """Scale [0, 1] for every criterion."""
        return cls(np.zeros(n_criteria), np.ones(n_criteria))

    @classmethod
    def from_pairs(cls, X, Y):
        """Scale containing [0, 1] and every value observed in X and Y."""
        lower = np.minimum(0.0, np.minimum(X.min(axis=0), Y.min(axis=0)))
        upper = np.maximum(1.0, np.maximum(X.max(axis=0), Y.max(axis=0)))
        return cls(lower.astype(float), upper.astype(float))

    @property
    def n_criteria(self):
        return len(self.lower)

    def transform(self, X):
        """Map X to [0, 1] criterion by criterion (identity for the unit scale), with clipping."""
        X = np.asarray(X, dtype=float)
        return np.clip((X - self.lower) / (self.upper - self.lower), 0.0, 1.0)

    def breakpoints(self, n_pieces):
        """(n, L + 1) breakpoints x_i^l of every criterion, on the raw scale."""
        unit = breakpoints(n_pieces)
        return self.lower[:, None] + (self.upper - self.lower)[:, None] * unit[None, :]


def interpolation_weights(X_unit, n_pieces=DEFAULT_N_PIECES):
    """Linear interpolation weights on the breakpoints ("hat" basis).

    For x_i between x_i^l and x_i^{l+1}, with t = (x_i - x_i^l) / (x_i^{l+1} - x_i^l):
    u_i(x_i) = (1 - t) u_i(x_i^l) + t u_i(x_i^{l+1}). The weight of breakpoint l is 1 - t, the
    weight of breakpoint l + 1 is t, all other weights are 0.

    Parameters
    ----------
    X_unit: np.ndarray
        (P, n) alternatives already mapped to [0, 1] (see CriteriaScale.transform).
    n_pieces: int
        Number of pieces L.

    Returns
    -------
    np.ndarray
        (P, n, L + 1) weights. For every (p, i) they are >= 0 and sum to 1.
        u_k(x_p) = np.sum(weights[p] * values[k]).
    """
    X_unit = np.clip(np.asarray(X_unit, dtype=float), 0.0, 1.0)
    scaled = X_unit * n_pieces
    left = np.minimum(np.floor(scaled).astype(int), n_pieces - 1)  # x = 1 falls in the last piece
    t = scaled - left
    n_samples, n_criteria = X_unit.shape
    weights = np.zeros((n_samples, n_criteria, n_pieces + 1))
    rows, cols = np.indices((n_samples, n_criteria))
    weights[rows, cols, left] = 1.0 - t
    weights[rows, cols, left + 1] += t
    return weights


def piece_fractions(X_unit, n_pieces=DEFAULT_N_PIECES):
    """Fraction of each piece covered by x ("increment" basis).

    f[p, i, l] = clip(L * x_i - l, 0, 1) for l = 0..L-1, so that
    u_i(x_i) = sum_l f[p, i, l] * increments[i, l].

    Parameters
    ----------
    X_unit: np.ndarray
        (P, n) alternatives already mapped to [0, 1].
    n_pieces: int
        Number of pieces L.

    Returns
    -------
    np.ndarray
        (P, n, L) fractions in [0, 1].
    """
    X_unit = np.clip(np.asarray(X_unit, dtype=float), 0.0, 1.0)
    pieces = np.arange(n_pieces)
    return np.clip(X_unit[:, :, None] * n_pieces - pieces[None, None, :], 0.0, 1.0)


def pair_differences(X, Y, n_pieces=DEFAULT_N_PIECES, scale=None, basis="values"):
    """Encoded differences D_j = phi(x^(j)) - phi(y^(j)), flattened.

    With this matrix, u_k(x^(j)) - u_k(y^(j)) = D[j] @ theta_k, where theta_k is
    values[k].ravel() (basis "values") or increments[k].ravel() (basis "increments").
    This is the only quantity a MIP or an LP needs to write the preference constraints.

    Parameters
    ----------
    X, Y: np.ndarray
        (P, n) preferred and unchosen alternatives, raw scale.
    n_pieces: int
        Number of pieces L.
    scale: CriteriaScale or None
        Scale of the criteria. None means [0, 1] for every criterion.
    basis: str
        "values" (columns = breakpoints, n * (L + 1) columns) or
        "increments" (columns = pieces, n * L columns).

    Returns
    -------
    np.ndarray
        (P, n * (L + 1)) or (P, n * L) matrix. Column order: criterion major, then breakpoint
        or piece, i.e. column i * (L + 1) + l (values) or i * L + l (increments).
    """
    scale = scale if scale is not None else CriteriaScale.unit(X.shape[1])
    encode = {"values": interpolation_weights, "increments": piece_fractions}[basis]
    D = encode(scale.transform(X), n_pieces) - encode(scale.transform(Y), n_pieces)
    return D.reshape(len(X), -1)


def values_to_increments(values):
    """(K, n, L + 1) breakpoint values to (K, n, L) increments."""
    return np.diff(values, axis=-1)


def increments_to_values(increments):
    """(K, n, L) increments to (K, n, L + 1) breakpoint values, with u_i^k(x_i^0) = 0."""
    zeros = np.zeros(increments.shape[:-1] + (1,))
    return np.concatenate([zeros, np.cumsum(increments, axis=-1)], axis=-1)


def normalize_values(values):
    """Project raw breakpoint values on the UTA conventions.

    Shifts every marginal so that u_i^k(x_i^0) = 0, removes tiny negative increments due to
    solver tolerances, then divides each cluster by its total utility sum_i u_i^k(x_i^L).
    A cluster with a null total gets equal weights on every piece (uninformative but valid).

    Parameters
    ----------
    values: np.ndarray
        (K, n, L + 1) values, possibly slightly off the conventions.

    Returns
    -------
    np.ndarray
        (K, n, L + 1) values satisfying monotonicity and normalisation.
    """
    increments = np.maximum(values_to_increments(np.asarray(values, dtype=float)), 0.0)
    totals = increments.sum(axis=(1, 2), keepdims=True)
    uniform = np.full_like(increments, 1.0 / increments[0].size)
    increments = np.where(totals > 0, increments / np.where(totals > 0, totals, 1.0), uniform)
    return increments_to_values(increments)


def check_values(values, tol=TOLERANCE):
    """Raise ValueError if `values` breaks a UTA convention.

    Parameters
    ----------
    values: np.ndarray
        (K, n, L + 1) breakpoint values u_i^k(x_i^l).
    tol: float
        Accepted numerical violation.
    """
    values = np.asarray(values, dtype=float)
    if values.ndim != 3 or values.shape[-1] < 2:
        raise ValueError(f"values must have shape (K, n, L + 1) with L >= 1, got {values.shape}")
    if not np.all(np.isfinite(values)):
        raise ValueError("values contain NaN or inf")
    if np.abs(values[:, :, 0]).max() > tol:
        raise ValueError("u_i^k(x_i^0) must be 0 for every criterion and cluster")
    if values_to_increments(values).min() < -tol:
        raise ValueError("marginal utilities must be non decreasing")
    totals = values[:, :, -1].sum(axis=1)
    if np.abs(totals - 1.0).max() > tol:
        raise ValueError(f"sum_i u_i^k(x_i^L) must be 1 for every cluster, got {totals}")


def criteria_weights(values):
    """Weight of each criterion in each cluster, u_i^k(x_i^L). Rows sum to 1.

    Returns
    -------
    np.ndarray
        (K, n) weights.
    """
    return np.asarray(values)[:, :, -1]


@dataclass
class UTAFunctions:
    """K additive utility functions with piecewise linear marginals: the fitted parameters.

    Both models end their `fit` by building one of these objects. Everything downstream
    (predict_utility, metrics, plots, report tables) only reads it, so MIP and heuristic
    results are computed, displayed and compared with exactly the same code.

    Attributes
    ----------
    values: np.ndarray
        (K, n, L + 1) breakpoint values u_i^k(x_i^l), following the UTA conventions.
    scale: CriteriaScale
        Scale of the criteria (breakpoints on the raw scale: scale.breakpoints(L)).
    """

    values: np.ndarray
    scale: CriteriaScale

    def __post_init__(self):
        self.values = np.asarray(self.values, dtype=float)
        check_values(self.values)
        if self.scale.n_criteria != self.n_criteria:
            raise ValueError("scale and values do not have the same number of criteria")

    @classmethod
    def from_increments(cls, increments, scale):
        """Build from (K, n, L) increments (e.g. the variables of an LP)."""
        return cls(increments_to_values(np.asarray(increments, dtype=float)), scale)

    @property
    def n_clusters(self):
        return self.values.shape[0]

    @property
    def n_criteria(self):
        return self.values.shape[1]

    @property
    def n_pieces(self):
        return self.values.shape[2] - 1

    @property
    def increments(self):
        return values_to_increments(self.values)

    @property
    def weights(self):
        """(K, n) weight u_i^k(x_i^L) of each criterion in each cluster."""
        return criteria_weights(self.values)

    def utility(self, X):
        """(P, K) utilities u_k(x) of every alternative for every cluster."""
        X = np.atleast_2d(np.asarray(X, dtype=float))
        weights = interpolation_weights(self.scale.transform(X), self.n_pieces)
        return np.einsum("pil,kil->pk", weights, self.values)

    def marginal(self, k, i, x):
        """Marginal utility u_i^k evaluated at raw values x (array-like)."""
        x = np.asarray(x, dtype=float)
        grid = self.scale.breakpoints(self.n_pieces)[i]
        return np.interp(np.clip(x, grid[0], grid[-1]), grid, self.values[k, i])
