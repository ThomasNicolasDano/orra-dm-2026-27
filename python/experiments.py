"""Shared experiment harness: load data, split like evaluation.py, measure, log results.

Every number that goes into the report must come from `evaluate` / `run_experiment`, so that
MIP and heuristic are measured with the same code. Rationale in `0_socle_commun/Socle_commun.pdf`.

Command line (from the repository root):

    python python/experiments.py --model mip --dataset dataset_4
    python python/experiments.py --model heuristic --dataset dataset_10 --split evaluation
    python python/experiments.py --model mip --dataset synthetic --pairs 200 --criteria 4 --clusters 2
"""

import argparse
import csv
import datetime
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import metrics  # noqa: E402
from common import Timer  # noqa: E402
from data import Dataloader  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
RESULTS_FILE = os.path.join(ROOT, "results", "runs.csv")

# Same seed and ratio as evaluation.py (heuristic part).
EVALUATION_SEED = 123
EVALUATION_TRAIN_RATIO = 0.8


def load_dataset(name, data_dir=DATA_DIR):
    """Load X, Y and the ground truth Z of a dataset folder (dataset_4, dataset_10...).

    Z is returned for evaluation only: it must never be given to a model.
    """
    loader = Dataloader(os.path.join(data_dir, name))
    X, Y = loader.load()
    if X is None:
        raise FileNotFoundError(f"no dataset at {os.path.join(data_dir, name)} (git lfs pull?)")
    return X, Y, loader.get_ground_truth_labels()


def evaluation_split(n_samples, seed=EVALUATION_SEED, train_ratio=EVALUATION_TRAIN_RATIO):
    """Train and test indexes, identical to the split made by evaluation.py.

    evaluation.py uses the global numpy generator; we reproduce it with a dedicated
    RandomState so that calling this function does not change the global state.
    """
    indexes = np.linspace(0, n_samples - 1, num=n_samples, dtype=int)
    np.random.RandomState(seed).shuffle(indexes)
    cut = int(len(indexes) * train_ratio)
    return indexes[:cut], indexes[cut:]


def evaluate(model, X, Y, Z=None):
    """Official metrics (metrics.py) of a fitted model on pairs X[j] > Y[j].

    Returns
    -------
    dict
        pairs_explained (share of pairs with u_k(x) > u_k(y) for at least one k),
        cluster_intersection (Rand index with Z, if Z is given),
        min_margin_share (share of pairs whose best margin reaches the model epsilon).
    """
    Ux, Uy = model.predict_utility(X), model.predict_utility(Y)
    result = {"pairs_explained": float(metrics.PairsExplained()(Ux, Uy))}
    if Z is not None:
        z_pred = np.argmax(Ux - Uy, axis=1)  # same rule as BaseModel.predict_cluster
        result["cluster_intersection"] = float(metrics.ClusterIntersection()(z_pred, np.asarray(Z)))
    epsilon = getattr(model, "epsilon", None)
    if epsilon is not None:
        result["min_margin_share"] = float(np.mean((Ux - Uy).max(axis=1) >= epsilon - 1e-12))
    return result


def run_experiment(model, X_train, Y_train, X_test=None, Y_test=None, Z_train=None, Z_test=None,
                   dataset="", note="", log=True):
    """Fit a model, measure it on train (and test), optionally append the result to results/runs.csv.

    Returns
    -------
    dict
        One row: model name and hyper-parameters, fit time, train and test metrics, commit.
    """
    with Timer() as timer:
        model.fit(X_train, Y_train)
    row = {
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "commit": git_commit(),
        "dataset": dataset,
        "model": type(model).__name__,
        "n_clusters": getattr(model, "n_clusters", ""),
        "n_pieces": getattr(model, "n_pieces", ""),
        "epsilon": getattr(model, "epsilon", ""),
        "seed": getattr(model, "seed", ""),
        "n_train": len(X_train),
        "n_test": 0 if X_test is None else len(X_test),
        "fit_seconds": round(timer.seconds, 3),
    }
    for key, value in evaluate(model, X_train, Y_train, Z_train).items():
        row[f"train_{key}"] = round(value, 6)
    if X_test is not None:
        for key, value in evaluate(model, X_test, Y_test, Z_test).items():
            row[f"test_{key}"] = round(value, 6)
    row["note"] = note
    if log:
        append_result(row)
    return row


def append_result(row, path=RESULTS_FILE):
    """Append one row to a CSV file, adding columns if new keys appear."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    rows.append({k: str(v) for k, v in row.items()})
    columns = []
    for r in rows:
        columns += [c for c in r if c not in columns]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, restval="")
        writer.writeheader()
        writer.writerows(rows)


def git_commit():
    """Short hash of the current commit (with '+' if the tree has uncommitted changes)."""
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                                         stderr=subprocess.DEVNULL, text=True).strip()
        dirty = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"],
                                        cwd=ROOT, stderr=subprocess.DEVNULL, text=True).strip()
        return commit + ("+" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _build_model(name, args):
    from models import HeuristicModel, TwoClustersMIP

    kwargs = {"n_clusters": args.clusters, "n_pieces": args.pieces, "epsilon": args.epsilon,
              "seed": args.seed, "verbose": args.verbose}
    if args.time_limit is not None:
        kwargs["time_limit"] = args.time_limit
    return {"mip": TwoClustersMIP, "heuristic": HeuristicModel}[name](**kwargs)


def main(argv=None):
    from uta import DEFAULT_EPSILON, DEFAULT_N_PIECES, DEFAULT_SEED

    parser = argparse.ArgumentParser(description="Fit a model and log its metrics in results/runs.csv")
    parser.add_argument("--model", choices=["mip", "heuristic"], required=True)
    parser.add_argument("--dataset", default="dataset_4", help="folder in data/, or 'synthetic'")
    parser.add_argument("--split", choices=["none", "evaluation"], default="none",
                        help="'evaluation': 80/20 split of evaluation.py")
    parser.add_argument("--clusters", type=int, default=None)
    parser.add_argument("--pieces", type=int, default=DEFAULT_N_PIECES)
    parser.add_argument("--epsilon", type=float, default=DEFAULT_EPSILON)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--time-limit", type=float, default=None)
    parser.add_argument("--pairs", type=int, default=200, help="synthetic only")
    parser.add_argument("--criteria", type=int, default=4, help="synthetic only")
    parser.add_argument("--noise", type=float, default=0.0, help="synthetic only")
    parser.add_argument("--note", default="")
    parser.add_argument("--no-log", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    if args.dataset == "synthetic":
        from synthetic import generate_pairs

        clusters = args.clusters or 2
        X, Y, Z, _ = generate_pairs(args.pairs, args.criteria, clusters, n_pieces=args.pieces,
                                    noise=args.noise, seed=args.seed)
        dataset = f"synthetic(P={args.pairs},n={args.criteria},K={clusters},noise={args.noise})"
    else:
        X, Y, Z = load_dataset(args.dataset)
        dataset = args.dataset
    if args.clusters is None:
        args.clusters = len(np.unique(Z)) if Z is not None else 2

    model = _build_model(args.model, args)
    if args.split == "evaluation":
        train, test = evaluation_split(len(X))
        row = run_experiment(model, X[train], Y[train], X[test], Y[test],
                             None if Z is None else Z[train], None if Z is None else Z[test],
                             dataset=dataset, note=args.note, log=not args.no_log)
    else:
        row = run_experiment(model, X, Y, Z_train=Z, dataset=dataset, note=args.note,
                             log=not args.no_log)
    for key, value in row.items():
        print(f"{key:>28}: {value}")
    if hasattr(model, "describe"):
        print(model.describe())


if __name__ == "__main__":
    main()
