import pickle
from abc import abstractmethod

import numpy as np

from common import check_pairs, get_logger, make_rng
from uta import (DEFAULT_EPSILON, DEFAULT_N_PIECES, DEFAULT_SEED, CriteriaScale, UTAFunctions,
                 check_values, increments_to_values, normalize_values, pair_differences)

# Tolerance used to accept a solver output before projecting it on the UTA conventions.
# Looser than uta.TOLERANCE: solvers return values that are only feasible up to ~1e-6 to 1e-9.
SOLVER_TOLERANCE = 1e-4


class BaseModel(object):
    """
    Base class for models, to be used as coding pattern skeleton.
    Can be used for a model on a single cluster or on multiple clusters"""

    def __init__(self):
        """Initialization of your model and its hyper-parameters"""
        pass

    @abstractmethod
    def fit(self, X, Y):
        """Fit function to find the parameters according to (X, Y) data.
        (X, Y) formatting must be so that X[i] is preferred to Y[i] for all i.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) features of elements preferred to Y elements
        Y: np.ndarray
            (n_samples, n_features) features of unchosen elements
        """
        # Customize what happens in the fit function
        return

    @abstractmethod
    def predict_utility(self, X):
        """Method to call the decision function of your model

        Parameters:
        -----------
        X: np.ndarray
            (n_samples, n_features) list of features of elements

        Returns
        -------
        np.ndarray:
            (n_samples, n_clusters) array of decision function value for each cluster.
        """
        # Customize what happens in the predict utility function
        return

    def predict_preference(self, X, Y):
        """Method to predict which pair is preferred between X[i] and Y[i] for all i.
        Returns a preference for each cluster.

        Parameters
        -----------
        X: np.ndarray
            (n_samples, n_features) list of features of elements to compare with Y elements of same index
        Y: np.ndarray
            (n_samples, n_features) list of features of elements to compare with X elements of same index

        Returns
        -------
        np.ndarray:
            (n_samples, n_clusters) array of preferences for each cluster. 1 if X is preferred to Y, 0 otherwise
        """
        X_u = self.predict_utility(X)
        Y_u = self.predict_utility(Y)

        return (X_u - Y_u > 0).astype(int)

    def predict_cluster(self, X, Y):
        """Predict which cluster prefers X over Y THE MOST, meaning that if several cluster prefer X over Y, it will
        be assigned to the cluster showing the highest utility difference). The reversal is True if none of the clusters
        prefer X over Y.
        Compared to predict_preference, it indicates a cluster index.

        Parameters
        -----------
        X: np.ndarray
            (n_samples, n_features) list of features of elements to compare with Y elements of same index
        Y: np.ndarray
            (n_samples, n_features) list of features of elements to compare with X elements of same index

        Returns
        -------
        np.ndarray:
            (n_samples, ) index of cluster with highest preference difference between X and Y.
        """
        X_u = self.predict_utility(X)
        Y_u = self.predict_utility(Y)

        return np.argmax(X_u - Y_u, axis=1)

    def save_model(self, path):
        """Save the model in a pickle file. Don't hesitate to change it in the child class if needed

        Parameters
        ----------
        path: str
            path indicating the file in which the model will be saved
        """
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @classmethod
    def load_model(clf, path):
        """Load a model saved in a pickle file. Don't hesitate to change it in the child class if needed

        Parameters
        ----------
        path: str
            path indicating the path to the file to load
        """
        with open(path, "rb") as f:
            model = pickle.load(f)
        return model


class RandomExampleModel(BaseModel):
    """Example of a model on two clusters, drawing random coefficients.
    You can use it to understand how to write your own model and the data format that we are waiting for.
    This model does not work well but you should have the same data formatting with TwoClustersMIP.
    """

    def __init__(self):
        self.seed = 444
        self.weights = self.instantiate()

    def instantiate(self):
        """No particular instantiation"""
        return []

    def fit(self, X, Y):
        """fit function, sets random weights for each cluster. Totally independant from X & Y.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) features of elements preferred to Y elements
        Y: np.ndarray
            (n_samples, n_features) features of unchosen elements
        """
        np.random.seed(self.seed)
        num_features = X.shape[1]
        weights_1 = np.random.rand(num_features) # Weights cluster 1
        weights_2 = np.random.rand(num_features) # Weights cluster 2

        weights_1 = weights_1 / np.sum(weights_1)
        weights_2 = weights_2 / np.sum(weights_2)
        self.weights = [weights_1, weights_2]
        return self

    def predict_utility(self, X):
        """Simple utility function from random weights.

        Parameters:
        -----------
        X: np.ndarray
            (n_samples, n_features) list of features of elements

        Returns
        -------
        np.ndarray:
            (n_samples, n_clusters) array of decision function value for each cluster.
        """
        u_1 = np.dot(X, self.weights[0]) # Utility for cluster 1 = X^T.w_1
        u_2 = np.dot(X, self.weights[1]) # Utility for cluster 2 = X^T.w_2
        return np.stack([u_1, u_2], axis=1) # Stacking utilities over cluster on axis 1


class UTAClusterModel(BaseModel):
    """Common base of TwoClustersMIP and HeuristicModel: K UTA functions, one per cluster.

    The shared part (input checks, criteria scale, predict_utility, interpretation helpers) is
    written once here, so that both models produce utilities on the same scale and in the same
    format. A child class only has to write `fit`, which must:

    1. call `X, Y = self._prepare_fit(X, Y)` first (checks, scale of the criteria),
    2. find the breakpoint values u_i^k(x_i^l), with its own method (MIP, heuristic...),
    3. end with `self._set_solution(values=..., labels=..., **info)` and `return self`.

    Rationale of every convention: `0_socle_commun/Socle_commun.pdf`.

    Parameters
    ----------
    n_clusters: int
        Number of clusters K.
    n_pieces: int
        Number of linear pieces L of each marginal utility.
    epsilon: float
        Margin: pair j is explained by cluster k when u_k(x^(j)) - u_k(y^(j)) >= epsilon.
    seed: int
        Seed of the local random generator (self.rng_), for reproducibility.
    time_limit: float or None
        Time budget of `fit` in seconds (None: no limit). evaluation.py sets none, so each model
        must enforce its own.
    verbose: bool
        Print progress through `self.logger`.

    Attributes (available after fit)
    --------------------------------
    uta_: uta.UTAFunctions
        The fitted functions. uta_.values has shape (K, n, L + 1) and holds u_i^k(x_i^l).
    labels_: np.ndarray or None
        (P,) cluster assigned to each training pair by the model itself, when it has one.
    fit_info_: dict
        Free diagnostics of the fit (time, solver status, objective, iterations...).
    """

    def __init__(self, n_clusters=2, n_pieces=DEFAULT_N_PIECES, epsilon=DEFAULT_EPSILON,
                 seed=DEFAULT_SEED, time_limit=None, verbose=False):
        if int(n_clusters) < 1 or int(n_pieces) < 1:
            raise ValueError("n_clusters and n_pieces must be positive integers")
        if epsilon < 0:
            raise ValueError("epsilon must be non negative")
        self.n_clusters = int(n_clusters)
        self.n_pieces = int(n_pieces)
        self.epsilon = float(epsilon)
        self.seed = seed
        self.time_limit = time_limit
        self.verbose = verbose
        self.logger = get_logger(type(self).__name__, verbose)
        self.uta_ = None
        self.labels_ = None
        self.fit_info_ = {}

    # ------------------------------------------------------------------ to write in children
    def fit(self, X, Y):
        """Estimate the K utility functions from pairs X[j] > Y[j]. To write in each child.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) features of elements preferred to Y elements
        Y: np.ndarray
            (n_samples, n_features) features of unchosen elements
        """
        raise NotImplementedError(f"{type(self).__name__}.fit is not written yet")

    # ------------------------------------------------------------------ helpers for fit
    def _prepare_fit(self, X, Y):
        """Check the pairs, learn the criteria scale and reset the random generator."""
        X, Y = check_pairs(X, Y)
        self.scale_ = CriteriaScale.from_pairs(X, Y)
        self.rng_ = make_rng(self.seed)
        self.uta_, self.labels_, self.fit_info_ = None, None, {}
        return X, Y

    def _set_solution(self, values=None, increments=None, labels=None, **info):
        """Store the solution found by fit, after checking and cleaning it.

        Give either `values` (K, n, L + 1) or `increments` (K, n, L). Solver outputs are first
        checked against the UTA conventions with a loose tolerance (to catch modelling bugs),
        then projected exactly on them (to remove solver noise).
        """
        if (values is None) == (increments is None):
            raise ValueError("give exactly one of values and increments")
        if values is None:
            values = increments_to_values(np.asarray(increments, dtype=float))
        values = np.asarray(values, dtype=float)
        expected = (self.n_clusters, self.scale_.n_criteria, self.n_pieces + 1)
        if values.shape != expected:
            raise ValueError(f"values must have shape {expected}, got {values.shape}")
        check_values(values, tol=SOLVER_TOLERANCE)
        self.uta_ = UTAFunctions(normalize_values(values), self.scale_)
        self.labels_ = None if labels is None else np.asarray(labels, dtype=int)
        self.fit_info_.update(info)
        return self

    def _pair_differences(self, X, Y, basis="values"):
        """Encoded differences D (P, n * (L + 1)) or (P, n * L): u_k(x_j) - u_k(y_j) = D[j] @ theta_k."""
        return pair_differences(X, Y, self.n_pieces, self.scale_, basis)

    # ------------------------------------------------------------------ shared outputs
    @property
    def is_fitted(self):
        return self.uta_ is not None

    def predict_utility(self, X):
        """Return the utility of each alternative for each cluster.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) list of features of elements

        Returns
        -------
        np.ndarray:
            (n_samples, n_clusters) array of decision function value for each cluster.
        """
        if not self.is_fitted:
            raise RuntimeError(f"{type(self).__name__} must be fitted before predict_utility")
        return self.uta_.utility(X)

    @property
    def marginal_values(self):
        """(K, n, L + 1) breakpoint values u_i^k(x_i^l)."""
        return self.uta_.values

    @property
    def criteria_weights(self):
        """(K, n) weight u_i^k(x_i^L) of each criterion in each cluster (rows sum to 1)."""
        return self.uta_.weights

    def describe(self, feature_names=None):
        """Readable summary of the fitted functions (for logs, notebooks and the report)."""
        if not self.is_fitted:
            return f"{type(self).__name__} (not fitted)"
        names = feature_names or [f"crit_{i}" for i in range(self.uta_.n_criteria)]
        lines = [f"{type(self).__name__}: K={self.n_clusters}, L={self.n_pieces}, epsilon={self.epsilon:g}"]
        for k in range(self.n_clusters):
            weights = ", ".join(f"{n}={w:.2f}" for n, w in zip(names, self.criteria_weights[k]))
            lines.append(f"  cluster {k}: {weights}")
        return "\n".join(lines)


class TwoClustersMIP(UTAClusterModel):
    """MIP learning the clusters and one UTA function per cluster at once (branch `mip`).

    Uses the shared base UTAClusterModel: only `fit` has to be written. gurobipy must be
    imported INSIDE fit, not at the top of this file, so that the rest of the project (heuristic,
    tests) runs without a Gurobi license.
    """

    def __init__(self, n_pieces=DEFAULT_N_PIECES, n_clusters=2, epsilon=DEFAULT_EPSILON,
                 seed=DEFAULT_SEED, time_limit=300, verbose=False):
        """Initialization of the MIP.

        Parameters
        ----------
        n_pieces: int
            Number of pieces for the utility function of each feature.
        n_clusters: int
            Number of clusters to implement in the MIP.
        epsilon, seed, time_limit, verbose:
            See UTAClusterModel. time_limit is a starting budget, to tune on the `mip` branch.
        """
        super().__init__(n_clusters=n_clusters, n_pieces=n_pieces, epsilon=epsilon, seed=seed,
                         time_limit=time_limit, verbose=verbose)

    def fit(self, X, Y):
        """Estimation of the parameters - To be completed on the `mip` branch.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) features of elements preferred to Y elements
        Y: np.ndarray
            (n_samples, n_features) features of unchosen elements
        """
        X, Y = self._prepare_fit(X, Y)
        # To be completed: build and solve the MIP, then
        # return self._set_solution(values=..., labels=..., status=..., objective=...)
        raise NotImplementedError("TwoClustersMIP.fit is to be written on the mip branch")


class HeuristicModel(UTAClusterModel):
    """k-means where the centre of a cluster is a UTA function (branch `heuristique`).

    1. Initialise the clusters by k-means on the directions of X - Y; when a k-means start repeats
       one already tried, use K random UTA functions instead (diverse starting points).
    2. Alternate: one UTA linear program per cluster, then each pair goes to the cluster with
       the largest margin u_k(x) - u_k(y).
    3. Restart from n_init initialisations (within time_limit) and keep the run that explains the
       most training pairs, ties broken by separability (margin of the least separable cluster).

    Building blocks in python/heuristic.py, reasoning in 2_heuristique/Heuristique.pdf.
    """

    def __init__(self, n_clusters=3, n_pieces=DEFAULT_N_PIECES, epsilon=DEFAULT_EPSILON,
                 seed=DEFAULT_SEED, time_limit=240, verbose=False, n_init=10, max_iter=20):
        """Initialization of the Heuristic Model.

        Parameters
        ----------
        n_clusters: int
            Number of clusters to learn. evaluation.py calls HeuristicModel(n_clusters=3).
        n_pieces: int
            Number of linear pieces of each marginal utility function.
        epsilon, seed, time_limit, verbose:
            See UTAClusterModel. A new restart is only launched if it fits in time_limit (240 s:
            about 7 restarts on dataset_10, all 10 on dataset_4).
        n_init: int
            Maximum number of restarts (different k-means initialisations).
        max_iter: int
            Maximum number of alternations per restart.
        """
        super().__init__(n_clusters=n_clusters, n_pieces=n_pieces, epsilon=epsilon, seed=seed,
                         time_limit=time_limit, verbose=verbose)
        self.n_init = n_init
        self.max_iter = max_iter

    def fit(self, X, Y, groups=None):
        """Estimation of the parameters.

        Parameters
        ----------
        X: np.ndarray
            (n_samples, n_features) features of elements preferred to Y elements
        Y: np.ndarray
            (n_samples, n_features) features of unchosen elements
        groups: np.ndarray or None
            (n_samples,) optional id of the decision maker of each pair (cars: the choice id).
            Pairs with the same id are always put in the same cluster. None: pairs are independent
            (synthetic datasets, evaluation.py).
        """
        import time

        from heuristic import alternate, assign, kmeans_directions, random_function_labels, separability
        from metrics import ClusterIntersection

        X, Y = self._prepare_fit(X, Y)
        D = self._pair_differences(X, Y, basis="increments")
        start = time.perf_counter()
        best, runs, kmeans_starts = None, [], []
        rand_index = ClusterIntersection()
        for restart in range(self.n_init):
            elapsed = time.perf_counter() - start
            if restart > 0 and self.time_limit and elapsed * (restart + 1) / restart > self.time_limit:
                break  # the next restart would exceed the time budget
            # k-means start, unless it (almost) repeats one already tried: then a random start
            start_kind, labels = "random", None
            candidate = kmeans_directions(X, Y, self.n_clusters, self.rng_)
            if groups is not None:  # majority vote inside each group
                candidate = assign(np.eye(self.n_clusters)[candidate], groups)
            if all(rand_index(candidate, seen) < 0.95 for seen in kmeans_starts):
                start_kind, labels = "k-means", candidate
                kmeans_starts.append(candidate)
            if labels is None:
                labels = random_function_labels(D, self.n_clusters, self.rng_, groups)
            thetas, labels, n_iter = alternate(D, labels, self.n_clusters, self.epsilon, self.max_iter,
                                               groups=groups)
            # First explain as many pairs as possible (rounded: near ties count as ties),
            # then prefer the partition whose least separable cluster has the largest margin.
            explained = float(np.mean((D @ thetas.T > 0).any(axis=1)))
            score = (round(explained, 3), separability(D, labels, self.n_clusters))
            runs.append({"start": start_kind, "explained": explained, "separability": score[1],
                         "iterations": n_iter})
            self.logger.info(f"restart {restart} ({start_kind}): explained {explained:.4f}, "
                             f"separability {score[1]:+.5f}, {n_iter} it")
            if best is None or score > best[0]:
                best = (score, thetas, labels)
        score, thetas, labels = best
        increments = thetas.reshape(self.n_clusters, X.shape[1], self.n_pieces)
        return self._set_solution(increments=increments, labels=labels, separability=score[1], runs=runs,
                                  seconds=time.perf_counter() - start)
