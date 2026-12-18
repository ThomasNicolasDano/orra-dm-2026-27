"""The synthetic generator produces pairs consistent with its known functions."""

import numpy as np
import pytest

from synthetic import SELECTIONS, generate_pairs


@pytest.mark.parametrize("selection", SELECTIONS)
def test_pairs_follow_their_own_cluster(selection):
    X, Y, Z, truth = generate_pairs(300, 4, 3, selection=selection, seed=2)
    rows = np.arange(len(Z))
    own = truth.utility(X)[rows, Z] - truth.utility(Y)[rows, Z]
    assert np.all(own >= 0)
    assert np.bincount(Z).tolist() == [100, 100, 100]


def test_contested_and_exclusive_selection():
    for selection, rule in [("contested", np.any), ("exclusive", np.all)]:
        X, Y, Z, truth = generate_pairs(300, 4, 3, selection=selection, seed=3)
        D = truth.utility(X) - truth.utility(Y)
        others = np.ones_like(D, dtype=bool)
        others[np.arange(len(Z)), Z] = False
        assert all(rule(D[j][others[j]] < 0) for j in range(len(Z)))


def test_non_dominated_selection():
    X, Y, Z, truth = generate_pairs(300, 4, 2, selection="non_dominated", seed=4)
    assert not np.any((X >= Y).all(axis=1) | (X <= Y).all(axis=1))


def test_generator_is_reproducible():
    a = generate_pairs(100, 3, 2, seed=7)
    b = generate_pairs(100, 3, 2, seed=7)
    for u, v in zip(a[:3], b[:3]):
        np.testing.assert_array_equal(u, v)


def test_noise_creates_contradictions():
    X, Y, Z, truth = generate_pairs(1000, 4, 2, noise=0.05, seed=5)
    rows = np.arange(len(Z))
    own = truth.utility(X)[rows, Z] - truth.utility(Y)[rows, Z]
    assert 0 < np.mean(own < 0) < 0.5


def test_plot_marginals_runs(tmp_path):
    pytest.importorskip("matplotlib")
    import matplotlib

    matplotlib.use("Agg")
    from plots import plot_marginals

    X, Y, Z, truth = generate_pairs(50, 3, 2, seed=6)
    path = tmp_path / "marginals.png"
    plot_marginals(truth, truth=truth, path=str(path), title="test")
    assert path.exists() and path.stat().st_size > 0
