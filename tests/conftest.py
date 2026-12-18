"""Fixtures shared by the tests. pyproject.toml puts python/ on the path."""

import os

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dataset_available(name):
    path = os.path.join(ROOT, "data", name, "X.npy")
    # A git-lfs pointer (data not pulled) is a small text file, not a .npy array
    return os.path.exists(path) and os.path.getsize(path) > 1000


@pytest.fixture
def rng():
    return np.random.default_rng(0)
