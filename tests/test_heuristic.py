"""HeuristicModel recovers known clusters on small synthetic data, reproducibly."""

import numpy as np

import heuristic
import metrics
from models import HeuristicModel
from synthetic import generate_pairs


def test_lp_explains_a_single_coherent_group():
    X, Y, Z, truth = generate_pairs(300, 3, 1, seed=0)
    from uta import pair_differences

    D = pair_differences(X, Y, 5, basis="increments")
    theta = heuristic.fit_cluster_lp(D, 1e-4)
    assert theta.min() >= -1e-9 and abs(theta.sum() - 1) < 1e-6
    assert np.mean(D @ theta > 0) > 0.99
    assert heuristic.max_margin(D) > 0


def test_recovers_two_synthetic_clusters():
    # Distinct decision makers (low Dirichlet concentration): the easy, well-posed case.
    # Nearly identical ones are a known limit, documented in docs/heuristique/Heuristique.pdf.
    X, Y, Z, truth = generate_pairs(1000, 4, 2, concentration=0.3, seed=0)
    model = HeuristicModel(n_clusters=2, n_init=4).fit(X, Y)
    assert metrics.PairsExplained().from_model(model, X, Y) > 0.98
    assert metrics.ClusterIntersection().from_model(model, X, Y, Z) > 0.9
    assert model.labels_.shape == (1000,)
    assert "separability" in model.fit_info_


def test_fit_is_reproducible():
    X, Y, Z, truth = generate_pairs(300, 3, 2, seed=2)
    a = HeuristicModel(n_clusters=2, n_init=2).fit(X, Y).predict_utility(X)
    b = HeuristicModel(n_clusters=2, n_init=2).fit(X, Y).predict_utility(X)
    np.testing.assert_allclose(a, b)
