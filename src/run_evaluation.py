"""Stage 2 of the study: evaluation on the held-out beans and stability. Run after run_study.py.

Reads chosen_k.csv, writes scores, contrasts, stability, null_silhouette, crosstab_Raw, crosstab_Z
and evaluation_info to results/.
"""
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import silhouette_score

import config as cfg
from data import features_and_labels, read_table, split
from evaluation import ari_difference_interval, ari_interval, common_space, null_silhouette, score
from pipelines import CONTRASTS, RECIPES, kmeans, transform_pair
from stability import bootstrap_stability, restart_stability


def main(out_dir):
    out = Path(out_dir)
    chosen_file = out / "chosen_k.csv"
    if not chosen_file.exists():
        raise FileNotFoundError(f"{chosen_file} not found. Run run_study.py first.")
    started = time.time()

    X, labels, names = features_and_labels(read_table())
    X_fit, X_hold, y_fit, y_hold = split(X, labels)
    chosen = pd.read_csv(chosen_file).set_index("recipe")
    Z_fit, Z_hold = common_space(X_fit, X_hold)
    finals, stability, nulls = [], [], []
    predictions = {}

    for recipe in RECIPES:
        t = time.time()
        A, B, prep = transform_pair(recipe, X_fit, X_hold)
        k_sil, k_gap = int(chosen.loc[recipe.name, "k_silhouette"]), int(chosen.loc[recipe.name, "k_gap"])
        for source, k in (("k=7", cfg.K_VARIETIES), ("silhouette", k_sil), ("gap", k_gap)):
            row, pred = score(recipe, A, B, Z_hold, y_hold, k)
            row["k_source"] = source
            row["ari_low"], row["ari_high"] = ari_interval(y_hold, pred)
            finals.append(row)
            if source == "k=7":
                predictions[recipe.name] = pred

        stability.append(restart_stability(recipe.name, A, B))
        stability.append(bootstrap_stability(recipe, X_fit, X_hold))
        real = silhouette_score(B, kmeans(cfg.K_VARIETIES).fit(A).predict(B))
        nulls.append({"recipe": recipe.name, "silhouette_real": real,
                      "silhouette_shuffled": null_silhouette(recipe, X_fit, X_hold, cfg.K_VARIETIES)})
        print(recipe.name, "evaluation done in", round(time.time() - t, 1), "s", flush=True)

    final = pd.DataFrame(finals)
    final.to_csv(out / "scores.csv", index=False)
    pd.DataFrame(stability).to_csv(out / "stability.csv", index=False)
    pd.DataFrame(nulls).to_csv(out / "null_silhouette.csv", index=False)

    contrasts = []
    at7 = final[final["k_source"] == "k=7"].set_index("recipe")
    for a, b in CONTRASTS:
        low, high = ari_difference_interval(y_hold, predictions[a], predictions[b])
        contrasts.append({"contrast": f"{a} minus {b}", "ari_difference": at7.loc[a, "ari"] - at7.loc[b, "ari"],
                          "low": low, "high": high})
    pd.DataFrame(contrasts).to_csv(out / "contrasts.csv", index=False)

    for name in ("Raw", "Z"):
        pd.crosstab(pd.Series(y_hold, name="variety"), pd.Series(predictions[name], name="cluster")) \
            .to_csv(out / f"crosstab_{name}.csv")

    versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "scikit_learn": sklearn.__version__, "platform": platform.platform()}
    (out / "evaluation_info.json").write_text(json.dumps(
        {"versions": versions, "seconds": round(time.time() - started, 1)}, indent=2))
    print("stage 2 finished in", round(time.time() - started, 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "results")
