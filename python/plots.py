"""Shared figures, so that MIP and heuristic results look the same in the report.

matplotlib is imported inside the functions: the models never depend on it.
"""

import numpy as np


def plot_marginals(uta, feature_names=None, truth=None, path=None, title=None):
    """One subplot per criterion, one line per cluster: the marginal utilities u_i^k.

    Parameters
    ----------
    uta: uta.UTAFunctions or a fitted UTAClusterModel
        Functions to draw.
    feature_names: list of str or None
        Names of the criteria.
    truth: uta.UTAFunctions or None
        True functions (synthetic data), drawn as dashed lines.
    path: str or None
        If given, the figure is saved there (png or pdf).
    title: str or None
        Title of the figure.

    Returns
    -------
    matplotlib.figure.Figure
    """
    import matplotlib.pyplot as plt

    uta = getattr(uta, "uta_", uta)
    n = uta.n_criteria
    names = feature_names or [f"critère {i}" for i in range(n)]
    cols = min(n, 5)
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(3.0 * cols, 2.6 * rows), squeeze=False,
                             sharey=True)
    grid = uta.scale.breakpoints(uta.n_pieces)
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for i, ax in enumerate(axes.ravel()):
        if i >= n:
            ax.axis("off")
            continue
        for k in range(uta.n_clusters):
            ax.plot(grid[i], uta.values[k, i], marker="o", ms=3, color=colors[k % len(colors)],
                    label=f"cluster {k}")
            if truth is not None and k < truth.n_clusters:
                ax.plot(truth.scale.breakpoints(truth.n_pieces)[i], truth.values[k, i], ls="--",
                        color=colors[k % len(colors)], alpha=0.6)
        ax.set_title(names[i], fontsize=9)
        ax.grid(alpha=0.3)
    axes[0, 0].set_ylabel("u_i^k")
    axes[0, 0].legend(fontsize=7)
    if title:
        fig.suptitle(title)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig
