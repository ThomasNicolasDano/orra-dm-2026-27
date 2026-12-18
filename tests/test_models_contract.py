"""Every model honours the contract expected by evaluation.py and metrics.py."""

import numpy as np
import pytest

import models
from synthetic import generate_pairs


class OracleModel(models.UTAClusterModel):
    """Test double: 'fits' by copying known functions, to test the shared base alone."""

    def __init__(self, truth, **kwargs):
        super().__init__(n_clusters=truth.n_clusters, n_pieces=truth.n_pieces, **kwargs)
        self.truth = truth

    def fit(self, X, Y):
        X, Y = self._prepare_fit(X, Y)
        return self._set_solution(values=self.truth.values, status="oracle")


@pytest.fixture
def synthetic():
    return generate_pairs(300, 4, 2, n_pieces=5, seed=1)


def test_skeletons_accept_evaluation_arguments():
    mip = models.TwoClustersMIP(n_clusters=2, n_pieces=5)
    heu = models.HeuristicModel(n_clusters=3)
    assert (mip.n_clusters, mip.n_pieces) == (2, 5)
    assert (heu.n_clusters, heu.n_pieces) == (3, 5)
    for model in (mip, heu):
        assert isinstance(model, models.BaseModel)
        assert model.seed == 123


def test_predict_before_fit_is_a_clear_error():
    with pytest.raises(RuntimeError):
        models.HeuristicModel().predict_utility(np.zeros((2, 4)))


def test_oracle_through_the_shared_base(synthetic):
    X, Y, Z, truth = synthetic
    model = OracleModel(truth).fit(X, Y)
    U = model.predict_utility(X)
    assert isinstance(U, np.ndarray) and U.shape == (len(X), 2)
    # Each pair is explained by its own cluster (noise = 0)
    rows = np.arange(len(Z))
    assert np.all(U[rows, Z] >= model.predict_utility(Y)[rows, Z])
    assert model.predict_preference(X, Y).shape == (len(X), 2)
    assert model.predict_cluster(X, Y).shape == (len(X),)
    assert model.criteria_weights.shape == (2, 4)
    assert "cluster 0" in model.describe()


def test_set_solution_rejects_a_wrong_shape(synthetic):
    X, Y, Z, truth = synthetic
    model = OracleModel(truth)
    model._prepare_fit(X, Y)
    with pytest.raises(ValueError):
        model._set_solution(values=truth.values[:, :, :-1])


def test_set_solution_cleans_solver_noise(synthetic):
    X, Y, Z, truth = synthetic
    model = OracleModel(truth)
    model._prepare_fit(X, Y)
    noisy = truth.values + 1e-7 * np.random.default_rng(0).standard_normal(truth.values.shape)
    noisy[:, :, 0] = 0
    model._set_solution(values=noisy)
    np.testing.assert_allclose(model.marginal_values[:, :, -1].sum(axis=1), 1.0)


def test_fit_does_not_touch_the_global_random_state(synthetic):
    X, Y, Z, truth = synthetic
    np.random.seed(5)
    expected = np.random.rand()
    np.random.seed(5)
    OracleModel(truth).fit(X, Y)
    assert np.random.rand() == expected


def test_model_can_be_saved_and_loaded(tmp_path, synthetic):
    X, Y, Z, truth = synthetic
    model = OracleModel(truth).fit(X, Y)
    path = tmp_path / "model.pkl"
    model.save_model(str(path))
    loaded = OracleModel.load_model(str(path))
    np.testing.assert_allclose(loaded.predict_utility(X), model.predict_utility(X))


@pytest.mark.parametrize("cls,kwargs", [(models.TwoClustersMIP, {"n_clusters": 2, "n_pieces": 5}),
                                        (models.HeuristicModel, {"n_clusters": 2})])
def test_real_models_contract(cls, kwargs, synthetic):
    """Activates by itself as soon as fit is written on the mip / heuristique branches."""
    X, Y, Z, truth = synthetic
    model = cls(**kwargs)
    try:
        model.fit(X, Y)
    except NotImplementedError:
        pytest.skip(f"{cls.__name__}.fit not written yet")
    except ImportError as error:  # e.g. gurobipy missing in a test environment
        pytest.skip(str(error))
    U = model.predict_utility(X)
    assert isinstance(U, np.ndarray) and U.shape == (len(X), model.n_clusters)
    assert np.all(np.isfinite(U))
    # Same scale for every cluster: utilities in [0, 1] (UTA normalisation)
    assert U.min() >= -1e-9 and U.max() <= 1 + 1e-9
