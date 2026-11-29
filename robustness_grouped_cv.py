"""
Robustness check added on 30 Nov 2026 in response to peer review (CUI JUNRUI).

Peer review point: the shipped notebook evaluates the preferred specification
(M3) with a single random 80/20 split. Because paginated platforms yield
several near-identical posts of the same estate, a random split lets such
posts straddle the training and test sets, which understates out-of-sample
error. The reviewer recommended grouped cross-validation (GroupKFold by
estate / sub-district) as the primary metric, with the random split kept only
as a comparison.

This script re-evaluates the M3 specification
    unit_price ~ ln(area) + bedrooms + district + orientation + floor
on exactly the same rows and with the same random seed as the notebook, using:
  1. the notebook's random 80/20 split (reproduced for verification), and
  2. 5-fold grouped cross-validation on the estate variable, so that every
     listing of one estate stays inside a single fold.

It does not modify the team's executed notebook; it is an independent check.
Prepared with AI assistance, following the project's AI-use declaration.

How to run:  python robustness_grouped_cv.py   (reads data/ beside this file)
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.model_selection import GroupKFold


def load_design() -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Build the M3 design matrix exactly as the notebook does (same rows)."""
    lst = pd.read_csv("data/zhuhai_listings_20261111_final.csv")
    df = lst.copy()
    df["ln_area"] = np.log(df.area)
    df["rooms_c"] = df.rooms.clip(upper=5).astype(int).astype(str)
    df["floor_c"] = df.floor_pos.fillna("unknown")
    df["orient_c"] = df.orientation.fillna("unknown")
    df = df.dropna(subset=["unit_price", "ln_area"]).reset_index(drop=True)

    X = pd.get_dummies(
        df[["ln_area", "rooms_c", "district", "orient_c", "floor_c"]],
        columns=["rooms_c", "district", "orient_c", "floor_c"],
        drop_first=True,
        dtype=float,
    )
    X = sm.add_constant(X)
    y = df["unit_price"]
    groups = df["estate"].fillna("unknown")
    return X, y, groups


def evaluate(train_idx, test_idx, X, y) -> tuple[float, float]:
    """Fit M3 on train rows, return (RMSE, MAPE) on test rows."""
    model = sm.OLS(y.iloc[train_idx], X.iloc[train_idx]).fit()
    pred = model.predict(X.iloc[test_idx])
    err = y.iloc[test_idx] - pred
    rmse = float(np.sqrt(np.mean(err**2)))
    mape = float(np.mean(np.abs(err / y.iloc[test_idx])) * 100)
    return rmse, mape


def main() -> None:
    X, y, groups = load_design()
    n = len(y)
    print(f"rows in M3 sample: {n} | design columns: {X.shape[1]}")

    # --- 1. the notebook's random 80/20 split (same seed), reproduced ---
    rng = np.random.default_rng(20261111)
    idx = rng.permutation(n)
    cut = int(n * 0.8)
    rmse_rand, mape_rand = evaluate(idx[:cut], idx[cut:], X, y)
    print(f"\n[1] Random 80/20 split (seed 20261111, as in the notebook)")
    print(f"    RMSE = {rmse_rand:,.0f} CNY per m2 | MAPE = {mape_rand:.1f}%")

    # --- 2. 5-fold grouped CV by estate ---
    gkf = GroupKFold(n_splits=5)
    fold_rows, all_err, all_pct = [], [], []
    for i, (train_idx, test_idx) in enumerate(gkf.split(X, y, groups=groups), start=1):
        rmse_i, mape_i = evaluate(train_idx, test_idx, X, y)
        n_estates = groups.iloc[test_idx].nunique()
        fold_rows.append((i, len(test_idx), n_estates, rmse_i, mape_i))
        pred = sm.OLS(y.iloc[train_idx], X.iloc[train_idx]).fit().predict(X.iloc[test_idx])
        all_err.extend((y.iloc[test_idx] - pred).tolist())
        all_pct.extend(((y.iloc[test_idx] - pred) / y.iloc[test_idx]).abs().tolist())

    rmse_grouped = float(np.sqrt(np.mean(np.square(all_err))))
    mape_grouped = float(np.mean(all_pct) * 100)
    fold_rmse = [r[3] for r in fold_rows]

    print(f"\n[2] Grouped 5-fold CV by estate ({groups.nunique()} estates)")
    print("    fold | test rows | estates | RMSE | MAPE")
    for i, n_test, n_est, rmse_i, mape_i in fold_rows:
        print(f"     {i}   |   {n_test:4d}    |   {n_est:3d}   | {rmse_i:7,.0f} | {mape_i:5.1f}%")
    print(f"    per-fold RMSE spread: {min(fold_rmse):,.0f} to {max(fold_rmse):,.0f}")
    print(f"    pooled RMSE = {rmse_grouped:,.0f} CNY per m2 | pooled MAPE = {mape_grouped:.1f}%")

    # --- comparison ---
    print("\n[3] Comparison")
    print(f"    random split RMSE {rmse_rand:,.0f} vs grouped CV RMSE {rmse_grouped:,.0f}"
          f"  (grouped is {(rmse_grouped / rmse_rand - 1) * 100:+.1f}%)")
    print(f"    random split MAPE {mape_rand:.1f}% vs grouped CV MAPE {mape_grouped:.1f}%")
    print("\nInterpretation: the grouped metric is the honest one, because same-")
    print("estate posts no longer straddle the split. The random-split figure")
    print("is kept as the comparison the reviewer asked for.")


if __name__ == "__main__":
    main()
