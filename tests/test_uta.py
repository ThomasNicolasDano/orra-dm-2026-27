"""The UTA toolkit computes utilities exactly as the conventions say."""

import numpy as np
import pytest

import uta
from uta import (CriteriaScale, UTAFunctions, big_m, check_values, increments_to_values,
                 interpolation_weights, normalize_values, pair_differences, piece_fractions,
                 values_to_increments)


def test_breakpoints_are_l_over_L():
    np.testing.assert_allclose(uta.breakpoints(5), [0, 0.2, 0.4, 0.6, 0.8, 1.0])


def test_big_m_is_one_plus_epsilon():
    assert big_m(1e-3) == pytest.approx(1.001)


def test_interpolation_by_hand():
    # One criterion, L = 2, breakpoints 0, 0.5, 1 with values 0, 0.8, 1
    values = np.array([[[0.0, 0.8, 1.0]]])
    f = UTAFunctions(values, CriteriaScale.unit(1))
    x = np.array([[0.0], [0.25], [0.5], [0.75], [1.0]])
    np.testing.assert_allclose(f.utility(x)[:, 0], [0.0, 0.4, 0.8, 0.9, 1.0])


def test_additive_two_criteria_by_hand():
    # u_1 linear with weight 0.3, u_2 concave with weight 0.7, L = 2
    values = np.array([[[0.0, 0.15, 0.3], [0.0, 0.6, 0.7]]])
    f = UTAFunctions(values, CriteriaScale.unit(2))
    assert f.utility([[0.5, 0.25]])[0, 0] == pytest.approx(0.15 + 0.3)
    assert f.utility([[1.0, 1.0]])[0, 0] == pytest.approx(1.0)
    assert f.utility([[0.0, 0.0]])[0, 0] == pytest.approx(0.0)


@pytest.mark.parametrize("n_pieces", [1, 2, 5, 8])
def test_weights_are_a_partition_of_unity(n_pieces, rng):
    X = rng.random((50, 3))
    X[0] = 0.0
    X[1] = 1.0
    w = interpolation_weights(X, n_pieces)
    assert w.shape == (50, 3, n_pieces + 1)
    assert w.min() >= 0
    np.testing.assert_allclose(w.sum(axis=2), 1.0)
    # The weights reproduce x itself (interpolation of the identity function)
    np.testing.assert_allclose(w @ uta.breakpoints(n_pieces), X)


@pytest.mark.parametrize("n_pieces", [1, 3, 5])
def test_both_bases_give_the_same_utility(n_pieces, rng):
    increments = rng.dirichlet(np.ones(4 * n_pieces), size=2).reshape(2, 4, n_pieces)
    values = increments_to_values(increments)
    X = rng.random((30, 4))
    by_values = np.einsum("pil,kil->pk", interpolation_weights(X, n_pieces), values)
    by_increments = np.einsum("pil,kil->pk", piece_fractions(X, n_pieces), increments)
    np.testing.assert_allclose(by_values, by_increments)


@pytest.mark.parametrize("basis", ["values", "increments"])
def test_pair_differences_give_utility_differences(basis, rng):
    f = UTAFunctions(increments_to_values(rng.dirichlet(np.ones(15), size=3).reshape(3, 3, 5)),
                     CriteriaScale.unit(3))
    X, Y = rng.random((40, 3)), rng.random((40, 3))
    D = pair_differences(X, Y, 5, basis=basis)
    theta = (f.values if basis == "values" else f.increments).reshape(3, -1)
    np.testing.assert_allclose(D @ theta.T, f.utility(X) - f.utility(Y), atol=1e-12)


def test_conversions_roundtrip(rng):
    increments = rng.random((2, 3, 4))
    np.testing.assert_allclose(values_to_increments(increments_to_values(increments)), increments)


def test_check_values_rejects_broken_conventions():
    good = increments_to_values(np.full((1, 2, 2), 0.25))
    check_values(good)
    with pytest.raises(ValueError):
        check_values(good * 2)  # not normalised
    bad = good.copy()
    bad[0, 0, 1] = 0.6  # decreasing afterwards
    with pytest.raises(ValueError):
        check_values(bad)
    shifted = good + 0.1  # u(x^0) != 0
    with pytest.raises(ValueError):
        check_values(shifted)


def test_normalize_values_projects_on_conventions(rng):
    raw = np.cumsum(rng.random((2, 3, 6)), axis=-1) * 7 + 3
    fixed = normalize_values(raw)
    check_values(fixed)
    # All-zero cluster gets a valid uniform function instead of a division by zero
    check_values(normalize_values(np.zeros((1, 2, 4))))


def test_utilities_are_in_unit_interval_and_comparable(rng):
    f = UTAFunctions(increments_to_values(rng.dirichlet(np.ones(10), size=3).reshape(3, 2, 5)),
                     CriteriaScale.unit(2))
    U = f.utility(rng.random((100, 2)))
    assert U.min() >= 0 and U.max() <= 1 + 1e-12
    np.testing.assert_allclose(f.utility([[1, 1]]), 1.0)


def test_scale_contains_unit_interval_and_clips():
    X = np.array([[0.2, -1.0], [0.4, 3.0]])
    scale = CriteriaScale.from_pairs(X, X)
    np.testing.assert_allclose(scale.lower, [0.0, -1.0])
    np.testing.assert_allclose(scale.upper, [1.0, 3.0])
    np.testing.assert_allclose(scale.transform([[0.5, 1.0]]), [[0.5, 0.5]])
    np.testing.assert_allclose(scale.transform([[2.0, -5.0]]), [[1.0, 0.0]])  # clipped


def test_marginal_matches_values():
    values = np.array([[[0.0, 0.8, 1.0]]])
    f = UTAFunctions(values, CriteriaScale.unit(1))
    np.testing.assert_allclose(f.marginal(0, 0, [0.0, 0.25, 0.5, 2.0]), [0.0, 0.4, 0.8, 1.0])
