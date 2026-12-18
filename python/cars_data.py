"""Loader turning the choice-learn car preferences dataset into preference pairs.

The raw dataset has one row per customer choice: the customer picked 1 car among 6 alternatives.
Each choice is converted into 5 preference pairs (X[i] chosen over Y[i]), which is the format
used by the rest of the project (Dataloader, BaseModel, metrics).

Run `python python/cars_data.py` for a quick self-check.
"""

import numpy as np

# Numeric attributes available for each of the 6 alternatives (columns price1..price6, etc.)
NUMERIC_FEATURES = ["price", "range", "acc", "speed", "pollution", "size", "space", "cost", "station"]

# Attributes for which a LOWER raw value is better. They are flipped (1 - scaled value) so that
# "higher is better" holds for every criterion, as expected by a monotone UTA model.
# This is our reading of the dataset (price, acceleration time, pollution, running cost):
# check it against the choice-learn documentation before relying on it in the report.
LOWER_IS_BETTER = {"price", "acc", "pollution", "cost"}

# Nominal attributes. They have no natural order, so they are excluded by default.
CATEGORICAL_FEATURES = {
    "type": ["regcar", "sportcar", "sportuv", "stwagon", "truck", "van"],
    "fuel": ["cng", "electric", "gasoline", "methanol"],
}

# Attributes describing the customer, not the cars. Useful to interpret the clusters afterwards.
CUSTOMER_FEATURES = ["college", "hsg2", "coml5"]

N_ALTERNATIVES = 6


def _alternative_matrix(df, name):
    """Return the (n_choices, 6) matrix of one attribute across the 6 alternatives."""
    return df[[f"{name}{i}" for i in range(1, N_ALTERNATIVES + 1)]].to_numpy()


def load_cars_pairs(include_categorical=False):
    """Load the car preferences dataset as preference pairs.

    Parameters
    ----------
    include_categorical: bool
        If True, add one-hot columns for the nominal attributes (type, fuel).
        Default False: only the monotone numeric criteria are kept.

    Returns
    -------
    X: np.ndarray
        (n_pairs, n_features) features of the chosen car, scaled to [0, 1], higher is better.
    Y: np.ndarray
        (n_pairs, n_features) features of one non chosen car, same scaling.
    meta: dict
        "feature_names": list of column names of X and Y,
        "choice_id": (n_pairs,) index of the original choice each pair comes from. Pairs of a
            same choice are correlated: split train and test on choice_id, never on pairs,
            otherwise the test set leaks into the training set.
        "customer": (n_pairs, 3) customer attributes (college, hsg2, coml5) of each pair.
    """
    # Imported here so that the rest of the project does not need tensorflow
    from choice_learn.datasets import load_car_preferences

    df = load_car_preferences(as_frame=True)
    n_choices = len(df)

    blocks = []  # each block has shape (n_choices, 6, n_columns)
    names = []

    for name in NUMERIC_FEATURES:
        values = _alternative_matrix(df, name).astype(float)
        low, high = values.min(), values.max()  # global scaling over all alternatives
        scaled = (values - low) / (high - low)
        if name in LOWER_IS_BETTER:
            scaled = 1.0 - scaled
        blocks.append(scaled[:, :, None])
        names.append(name)

    if include_categorical:
        for name, levels in CATEGORICAL_FEATURES.items():
            values = _alternative_matrix(df, name)
            for level in levels:
                blocks.append((values == level).astype(float)[:, :, None])
                names.append(f"{name}_{level}")

    features = np.concatenate(blocks, axis=2)  # (n_choices, 6, n_features)

    # "choice3" means that alternative number 3 was chosen
    chosen = df["choice"].str.replace("choice", "", regex=False).astype(int).to_numpy() - 1

    x_list, y_list, choice_ids = [], [], []
    for alt in range(N_ALTERNATIVES):
        mask_chosen = chosen != alt  # choices for which alt is NOT the chosen one
        idx = np.flatnonzero(mask_chosen)
        x_list.append(features[idx, chosen[idx], :])
        y_list.append(features[idx, alt, :])
        choice_ids.append(idx)

    X = np.concatenate(x_list, axis=0)
    Y = np.concatenate(y_list, axis=0)
    choice_id = np.concatenate(choice_ids, axis=0)

    # Sort by choice so that the 5 pairs of a choice are next to each other
    order = np.argsort(choice_id, kind="stable")
    X, Y, choice_id = X[order], Y[order], choice_id[order]

    customer = df[CUSTOMER_FEATURES].to_numpy(dtype=float)[choice_id]

    meta = {"feature_names": names, "choice_id": choice_id, "customer": customer}
    return X, Y, meta


if __name__ == "__main__":
    X, Y, meta = load_cars_pairs()
    n_choices = len(np.unique(meta["choice_id"]))
    print("pairs:", X.shape, "| choices:", n_choices, "| features:", meta["feature_names"])
    assert X.shape == Y.shape == (n_choices * (N_ALTERNATIVES - 1), len(NUMERIC_FEATURES))
    assert X.min() >= 0.0 and X.max() <= 1.0 and Y.min() >= 0.0 and Y.max() <= 1.0
    assert not np.isnan(X).any() and not np.isnan(Y).any()
    # Alternatives come in twins (1-2, 3-4, 5-6) with the same numeric attributes: they only differ
    # by type and fuel. A pair chosen/rejected between twins has X == Y on the numeric criteria,
    # so no numeric utility can ever explain it with a strict preference. Report how many.
    identical = (X == Y).all(axis=1)
    print("pairs with identical numeric profiles (chosen vs rejected):",
          int(identical.sum()), f"({identical.mean():.1%})")
    Xc, Yc, meta_c = load_cars_pairs(include_categorical=True)
    print("with categorical:", Xc.shape, "| first columns:", meta_c["feature_names"][:12])
    print("OK")
