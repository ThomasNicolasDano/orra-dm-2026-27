"""Small shared utilities: input checks, random generators, timing and logging.

Rationale in `0_socle_commun/Socle_commun.pdf` (engineering decisions).
"""

import logging
import time

import numpy as np


def check_pairs(X, Y):
    """Validate a set of preference pairs X[j] > Y[j] and return them as float arrays.

    Parameters
    ----------
    X, Y: array-like
        (P, n) preferred and unchosen alternatives.

    Returns
    -------
    X, Y: np.ndarray
        (P, n) float arrays.

    Raises
    ------
    ValueError
        If shapes differ, are not 2D, are empty, or contain NaN or inf.
    """
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    if X.ndim != 2 or X.shape != Y.shape:
        raise ValueError(f"X and Y must be 2D arrays of the same shape, got {X.shape} and {Y.shape}")
    if X.shape[0] == 0 or X.shape[1] == 0:
        raise ValueError("X and Y must contain at least one pair and one criterion")
    if not (np.all(np.isfinite(X)) and np.all(np.isfinite(Y))):
        raise ValueError("X and Y must not contain NaN or inf")
    return X, Y


def make_rng(seed):
    """Local random generator. Never call np.random.seed in a model: it would change the global
    state used by evaluation.py for its train/test split."""
    return np.random.default_rng(seed)


def get_logger(name, verbose=False):
    """Logger printing to the console when verbose is True, silent otherwise."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
        logger.addHandler(handler)
        logger.propagate = False
    logger.setLevel(logging.INFO if verbose else logging.WARNING)
    return logger


class Timer:
    """Context manager measuring wall-clock time.

    Examples
    --------
    >>> with Timer() as t:
    ...     model.fit(X, Y)
    >>> t.seconds
    """

    def __enter__(self):
        self._start = time.perf_counter()
        self.seconds = None
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self._start
        return False
