"""Stage 1 of the study: the data, the recipes and the choice of k. Run this first.

Writes feature_scale, pca_variance, k_curves, chosen_k, sensitivity and run_info to results/.
Stage 2 (run_evaluation.py) reads chosen_k.csv from here.
"""
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score

import config as cfg
from data import describe, drop_duplicates, features_and_labels, read_table, split
from evaluation import common_space, score
from pipelines import RECIPES, Recipe, Z, make_preprocessor, rotation_check, transform_pair
from selection import choose_by_gap, choose_by_silhouette, k_curve


def sensitivity(X, labels, X_fit, X_hold, y_hold):
    """Does the main comparison survive other data and preprocessing choices?"""
    rows = []

    def add(group, setting, recipe, fit, hold, y):
        A, B, prep = transform_pair(recipe, fit, hold)
        Zf, Zh = common_space(fit, hold)
        result, _ = score(recipe, A, B, Zh, y, cfg.K_VARIETIES)
        result.update(group=group, setting=setting)
        if recipe.pca is not None:
            result["components"] = int(prep.named_steps["pca"].n_components_)
        rows.append(result)

    for seed in cfg.SENSITIVITY_SPLIT_SEEDS:
        f, h, yf, yh = split(X, labels, seed=seed)
        for recipe in RECIPES:
            add("split_seed", seed, recipe, f, h, yh)

    Xd, yd = drop_duplicates(X, labels)
    f, h, yf, yh = split(Xd, yd)
    for recipe in RECIPES:
        add("duplicates_removed", len(Xd), recipe, f, h, yh)

    for share in (0.90, 0.99):
        add("pca_variance", share, Recipe("Raw+PCA", pca=share), X_fit, X_hold, y_hold)
        add("pca_variance", share, Recipe("Z+PCA", scaler="zscore", pca=share), X_fit, X_hold, y_hold)

    add("scaler", "minmax", Recipe("MinMax", scaler="minmax"), X_fit, X_hold, y_hold)
    add("scaler", "minmax", Recipe("MinMax+PCA", scaler="minmax", pca=cfg.PCA_VARIANCE), X_fit, X_hold, y_hold)
    return pd.DataFrame(rows)


def main(out_dir, skip_slow=False):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    started = time.time()

    table = read_table()
    info = describe(table)
    X, labels, names = features_and_labels(table)
    X_fit, X_hold, y_fit, y_hold = split(X, labels)
    info.update(fit_rows=len(X_fit), holdout_rows=len(X_hold))
    print(info, flush=True)

    # What the maths predicts: in raw units the variance sits in a couple of features.
    stds = X_fit.std(axis=0, ddof=1)
    variance_share = stds ** 2 / (stds ** 2).sum()
    pd.DataFrame({"feature": names, "std": stds, "variance_share": variance_share}) \
        .sort_values("variance_share", ascending=False).to_csv(out / "feature_scale.csv", index=False)
    info.update(std_ratio=float(stds.max() / stds.min()))

    pca_rows = []
    for recipe in RECIPES:
        if recipe.scaler == "none" and recipe.pca is None:
            full = PCA(svd_solver="full").fit(X_fit)
        elif recipe is Z:
            full = PCA(svd_solver="full").fit(make_preprocessor(Z).fit_transform(X_fit))
        else:
            continue
        for i, v in enumerate(np.cumsum(full.explained_variance_ratio_)[:8], 1):
            pca_rows.append({"scaling": recipe.name, "components": i, "cumulative_variance": v})
    pd.DataFrame(pca_rows).to_csv(out / "pca_variance.csv", index=False)

    curves, chosen = [], []
    for recipe in RECIPES:
        t = time.time()
        A, B, prep = transform_pair(recipe, X_fit, X_hold)
        components = int(prep.named_steps["pca"].n_components_) if recipe.pca is not None else X.shape[1]
        curve = k_curve(A, recipe.name)
        curves.append(curve)
        k_gap, gap_rule_met = choose_by_gap(curve)
        chosen.append({"recipe": recipe.name, "components": components, "k_silhouette": choose_by_silhouette(curve),
                       "k_gap": k_gap, "gap_rule_met": gap_rule_met})
        print(recipe.name, "k curve done in", round(time.time() - t, 1), "s", flush=True)
    pd.concat(curves).to_csv(out / "k_curves.csv", index=False)
    pd.DataFrame(chosen).to_csv(out / "chosen_k.csv", index=False)

    J_a, J_b, lab_a, lab_b = rotation_check(X_fit)
    checks = {"J_raw": J_a, "J_rotated": J_b, "relative_difference": abs(J_a - J_b) / J_a,
              "ari_between_partitions": adjusted_rand_score(lab_a, lab_b)}

    if not skip_slow:
        sensitivity(X, labels, X_fit, X_hold, y_hold).to_csv(out / "sensitivity.csv", index=False)

    versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "scikit_learn": sklearn.__version__, "platform": platform.platform()}
    settings = {k: getattr(cfg, k) for k in dir(cfg) if k.isupper() and k != "XLSX_SHA256"}
    (out / "run_info.json").write_text(json.dumps(
        {"data": info, "rotation_check": checks, "versions": versions, "settings": settings,
         "seconds": round(time.time() - started, 1)}, indent=2, default=str))
    print("stage 1 finished in", round(time.time() - started, 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "results")
