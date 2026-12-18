"""The experiment harness measures exactly like evaluation.py."""

import numpy as np
import pytest

import experiments
import metrics
from conftest import dataset_available
from test_models_contract import OracleModel
from synthetic import generate_pairs


def test_split_is_the_one_of_evaluation_py():
    n = 1000
    # Copy of the code of evaluation.py
    np.random.seed(123)
    indexes = np.linspace(0, n - 1, num=n, dtype=int)
    np.random.shuffle(indexes)
    expected_train, expected_test = indexes[: int(n * 0.8)], indexes[int(n * 0.8):]
    train, test = experiments.evaluation_split(n)
    np.testing.assert_array_equal(train, expected_train)
    np.testing.assert_array_equal(test, expected_test)


def test_evaluate_matches_official_metrics():
    X, Y, Z, truth = generate_pairs(400, 3, 2, seed=3)
    model = OracleModel(truth).fit(X, Y)
    result = experiments.evaluate(model, X, Y, Z)
    assert result["pairs_explained"] == pytest.approx(metrics.PairsExplained().from_model(model, X, Y))
    assert result["cluster_intersection"] == pytest.approx(
        metrics.ClusterIntersection().from_model(model, X, Y, Z))


def test_cluster_intersection_ignores_label_names():
    z = np.array([0, 0, 1, 1, 2, 2])
    ci = metrics.ClusterIntersection()
    assert ci(z, z) == pytest.approx(1.0)
    assert ci((z + 1) % 3, z) == pytest.approx(1.0)


def test_run_experiment_returns_a_complete_row():
    X, Y, Z, truth = generate_pairs(200, 3, 2, seed=4)
    row = experiments.run_experiment(OracleModel(truth), X, Y, Z_train=Z, dataset="toy", log=False)
    assert row["train_pairs_explained"] == pytest.approx(1.0)
    assert row["fit_seconds"] >= 0
    assert row["model"] == "OracleModel" and row["n_clusters"] == 2


def test_append_result_adds_columns(tmp_path):
    path = tmp_path / "runs.csv"
    experiments.append_result({"a": 1}, str(path))
    experiments.append_result({"a": 2, "b": 3}, str(path))
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0] == "a,b" and lines[2] == "2,3"


@pytest.mark.skipif(not dataset_available("dataset_4"), reason="data not pulled (git lfs)")
def test_datasets_have_the_expected_format():
    for name in ("dataset_4", "dataset_10"):
        if not dataset_available(name):
            continue
        X, Y, Z = experiments.load_dataset(name)
        assert X.shape == Y.shape and len(Z) == len(X)
        assert X.min() >= 0 and X.max() <= 1 and Y.min() >= 0 and Y.max() <= 1
