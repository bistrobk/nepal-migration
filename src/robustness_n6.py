"""N6 robustness checks for the two main models.

M3: 2011->2021 change in absentees per 100 ~ conflict + 2011 baselines + 2011 level
A3: 2001->2011 change ~ conflict + 2001 literacy + 2001 level

Checks: VIF, influential districts (Cook's D), population-weighted WLS,
conflict tertiles, leave-one-province-out, bootstrap CI, Moran's I on residuals
(queen contiguity from the district polygons), and a spatial-lag-of-X check.
Run after src/model_2011_2021.py (needs data/panel_wide.csv).
Writes results/n6_robustness.md and charts/07_robustness.png.
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

ROOT = Path(__file__).resolve().parents[1]
w = pd.read_csv(ROOT / "data/panel_wide.csv")
assert len(w) == 75

MODELS = {
    "M3 (2011→2021)": "d_absent_per100 ~ log_conflict + literacy_pct_2011 + electricity_pct_2011"
                      " + mobile_pct_2011 + absent_per100_2011",
    "A3 (2001→2011)": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001",
}
V = "log_conflict"
rng = np.random.default_rng(42)


def est(m, v=V):
    b, se, p = m.params[v], m.bse[v], m.pvalues[v]
    s = "***" if p < .01 else "**" if p < .05 else "*" if p < .1 else ""
    return f"{b:.3f}{s} ({se:.3f})"


# ---- spatial weights: queen contiguity from polygons -----------------------------
g = gpd.read_file(ROOT / "data/districts_75_official.geojson")
g = g.set_index("district").loc[w["district"]].reset_index()
geom = g.geometry.buffer(0) if g.crs is None or g.crs.is_geographic else g.geometry
W = np.zeros((75, 75))
for i in range(75):
    nb = geom.touches(geom.iloc[i]) | geom.intersects(geom.iloc[i].buffer(1e-4))
    nb.iloc[i] = False
    W[i, nb.values] = 1
isolates = int((W.sum(1) == 0).sum())
Wr = W / np.where(W.sum(1, keepdims=True) == 0, 1, W.sum(1, keepdims=True))  # row-standardised


def morans_i(x, perms=999):
    z = x - x.mean()
    I = (z @ Wr @ z) / (z @ z) * (len(z) / Wr.sum())
    sims = np.empty(perms)
    for k in range(perms):
        zp = rng.permutation(z)
        sims[k] = (zp @ Wr @ zp) / (zp @ zp) * (len(z) / Wr.sum())
    p = (1 + (np.abs(sims - sims.mean()) >= abs(I - sims.mean())).sum()) / (perms + 1)
    return I, p


w["W_log_conflict"] = Wr @ w["log_conflict"].values
w["conflict_tertile"] = pd.qcut(w["log_conflict"], 3, labels=["low", "mid", "high"])

out = ["# N6 robustness checks",
       "",
       "Run by `src/robustness_n6.py`. Coefficient on log conflict deaths per 1,000 (UCDP 1996–2006), "
       "HC1 robust SE in brackets. `*` p<0.1, `**` p<0.05, `***` p<0.01.",
       f"Spatial weights: queen contiguity from district polygons, row-standardised; "
       f"mean {W.sum(1).mean():.1f} neighbours, {isolates} isolates.",
       ""]
summary_rows, boot_draws, lopo = [], {}, {}

for name, f in MODELS.items():
    y = f.split("~")[0].strip()
    base = smf.ols(f, data=w).fit(cov_type="HC1")
    rows = [["Baseline (OLS, HC1)", est(base), int(base.nobs)]]

    # influential districts
    infl = smf.ols(f, data=w).fit().get_influence()
    cd = infl.cooks_distance[0]
    cut = 4 / len(w)
    drop = w.loc[cd > cut, "district"].tolist()
    m = smf.ols(f, data=w[cd <= cut]).fit(cov_type="HC1")
    rows.append([f"Drop Cook's D > 4/n ({len(drop)} districts)", est(m), int(m.nobs)])

    # trim outcome extremes
    lo, hi = w[y].quantile([.05, .95])
    m = smf.ols(f, data=w[w[y].between(lo, hi)]).fit(cov_type="HC1")
    rows.append(["Trim outcome to 5th–95th pct", est(m), int(m.nobs)])

    # population-weighted
    popcol = "population_2011" if "2011" in name.split("→")[0] else "population_2001"
    m = smf.wls(f, data=w, weights=w[popcol]).fit(cov_type="HC1")
    rows.append([f"WLS weighted by {popcol.replace('_', ' ')}", est(m), int(m.nobs)])

    # robust regression (Huber)
    m = smf.rlm(f, data=w).fit()
    rows.append(["Robust regression (Huber M)", est(m), int(m.nobs)])

    # conflict tertiles instead of log
    ft = f.replace("log_conflict", "C(conflict_tertile, Treatment('low'))")
    m = smf.ols(ft, data=w).fit(cov_type="HC1")
    for t in ["mid", "high"]:
        rows.append([f"Tertile dummy: {t} vs low conflict",
                     est(m, f"C(conflict_tertile, Treatment('low'))[T.{t}]"), int(m.nobs)])

    # INSEC measure
    m = smf.ols(f.replace("log_conflict", "log_conflict_insec"), data=w).fit(cov_type="HC1")
    rows.append(["INSEC killings instead of UCDP", est(m, "log_conflict_insec"), int(m.nobs)])

    # spatial lag of conflict (SLX)
    m = smf.ols(f + " + W_log_conflict", data=w).fit(cov_type="HC1")
    rows.append(["+ neighbours' conflict (SLX)", est(m), int(m.nobs)])
    rows.append(["   neighbours' conflict itself", est(m, "W_log_conflict"), ""])

    # province fixed effects (absorbs broad regional clustering)
    m = smf.ols(f + " + C(province)", data=w).fit(cov_type="HC1")
    rows.append(["+ province fixed effects", est(m), int(m.nobs)])
    I_fe, p_fe = morans_i(m.resid.values)

    # spatial error and spatial lag models (ML, spreg)
    import spreg
    from libpysal.weights import full2W
    Wl = full2W(W, ids=list(range(75))); Wl.transform = "r"
    xs = [t.strip() for t in f.split("~")[1].split("+")]
    yy, XX = w[[y]].values, w[xs].values
    k = xs.index(V) + 1
    se_ = spreg.ML_Error(yy, XX, w=Wl, name_x=xs)
    zp = se_.z_stat[k][1]
    rows.append([f"Spatial error model (ML), λ={se_.lam:.2f}",
                 f"{se_.betas[k][0]:.3f}{'***' if zp<.01 else '**' if zp<.05 else '*' if zp<.1 else ''} ({se_.std_err[k]:.3f})", 75])
    sl_ = spreg.ML_Lag(yy, XX, w=Wl, name_x=xs)
    zp = sl_.z_stat[k][1]
    rows.append([f"Spatial lag model (ML), ρ={sl_.rho:.2f}",
                 f"{sl_.betas[k][0]:.3f}{'***' if zp<.01 else '**' if zp<.05 else '*' if zp<.1 else ''} ({sl_.std_err[k]:.3f})", 75])

    # leave one province out
    lp = {}
    for p in sorted(w["province"].unique()):
        mm = smf.ols(f, data=w[w["province"] != p]).fit(cov_type="HC1")
        lp[p] = (mm.params[V], mm.bse[V])
    lopo[name] = lp
    b = [v[0] for v in lp.values()]
    rows.append([f"Leave one province out (range of 7)", f"{min(b):.3f} to {max(b):.3f}", "68–72"])

    # bootstrap
    draws = []
    for _ in range(2000):
        s = w.sample(len(w), replace=True, random_state=int(rng.integers(1e9)))
        draws.append(smf.ols(f, data=s).fit().params[V])
    draws = np.array(draws)
    boot_draws[name] = draws
    lo_ci, hi_ci = np.percentile(draws, [2.5, 97.5])
    rows.append(["Bootstrap 95% CI (2,000 draws)", f"[{lo_ci:.3f}, {hi_ci:.3f}]", 75])

    # VIF
    X = base.model.exog
    vif = {n: variance_inflation_factor(X, i) for i, n in enumerate(base.model.exog_names) if n != "Intercept"}

    # Moran's I
    I_y, p_y = morans_i(w[y].values)
    I_r, p_r = morans_i(base.resid.values)

    out += [f"## {name}", "", f"`{f}`", "",
            "| Check | Conflict coefficient (SE) | N |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    out += ["", f"Influential districts dropped: {', '.join(drop) if drop else 'none'}.", "",
            "VIF: " + ", ".join(f"{k} {v:.1f}" for k, v in vif.items()) +
            f" (max {max(vif.values()):.1f}; above 5 would be a worry).", "",
            f"Moran's I, outcome: {I_y:.3f} (p={p_y:.3f}). Residuals: {I_r:.3f} (p={p_r:.3f}). "
            f"Residuals with province effects: {I_fe:.3f} (p={p_fe:.3f}).", ""]
    summary_rows.append((name, base.params[V], lo_ci, hi_ci, I_r, p_r, max(vif.values()),
                         se_.betas[k][0], se_.z_stat[k][1]))

# ---- plain-English verdict -------------------------------------------------------
out += ["## What this says", ""]
for name, b, lo_ci, hi_ci, I_r, p_r, vmax, b_sem, p_sem in summary_rows:
    zero = "includes zero" if lo_ci <= 0 <= hi_ci else "excludes zero"
    sp = (f"residuals are spatially clustered (Moran's I {I_r:.2f}), so plain OLS SEs are too small; "
          f"the spatial error model gives {b_sem:.3f} (p={p_sem:.2f})") if p_r < .05 else "no clear spatial clustering left"
    out.append(f"- **{name}**: baseline {b:.3f}; bootstrap CI {zero}; {sp}; max VIF {vmax:.1f}.")
(ROOT / "results/n6_robustness.md").write_text("\n".join(out) + "\n")

# ---- chart: bootstrap + leave-one-province-out ----------------------------------
fig, ax = plt.subplots(2, 2, figsize=(11, 7))
for j, name in enumerate(MODELS):
    ax[0, j].hist(boot_draws[name], bins=50, color="#4C72B0", alpha=.8)
    ax[0, j].axvline(0, color="k", lw=1)
    ax[0, j].set_title(f"{name}: bootstrap conflict coefficient")
    lp = lopo[name]
    ks = list(lp)
    ax[1, j].errorbar([lp[k][0] for k in ks], range(len(ks)),
                      xerr=[1.96 * lp[k][1] for k in ks], fmt="o", color="#C44E52")
    ax[1, j].axvline(0, color="k", lw=1)
    ax[1, j].set_yticks(range(len(ks)), [f"drop P{k}" for k in ks])
    ax[1, j].set_title("Leave one province out (95% CI)")
fig.tight_layout()
fig.savefig(ROOT / "charts/07_robustness.png", dpi=130)
print("\n".join(out))
