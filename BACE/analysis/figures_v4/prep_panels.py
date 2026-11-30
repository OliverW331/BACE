"""Data for the added v4 panels (Fig. 2d, 4d, 5c, 5e). Saved outputs only; no model calls. Company bootstrap as in prep_fig2.py.
    BACE/.venv/bin/python -B BACE/analysis/figures_v4/prep_panels.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd
O = Path(__file__).resolve().parents[1] / "outputs"; D = O / "figures_v4/panel_data"; D.mkdir(parents=True, exist_ok=True); k = "generation_case_id"
m = pd.read_csv(O / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].copy(); assert len(m) == 1798
def ci(co, v):
    s = pd.DataFrame({"c": np.asarray(co), "v": np.asarray(v, float)}).groupby("c").v.agg(["sum", "count"]).sort_index().to_numpy()
    p = np.random.default_rng(20260921).integers(0, len(s), size=(2000, len(s))); r = s[p, 0].sum(1) / s[p, 1].sum(1)
    return 100 * s[:, 0].sum() / s[:, 1].sum(), 100 * np.quantile(r, .025), 100 * np.quantile(r, .975), len(s)
x = pd.read_csv(O / "revision_2026-11/01_exact_pairs_ragas.csv").merge(m[[k, "company_id"]], on=k); assert len(x) == 5709
a, e = x.year_in_text, x.cand_years
G = [("All identical claims", x.index == x.index), ("No year stated", a == "no_year"), ("Target year stated", a == "target_year"), ("Other year only", a == "other_year_only"),
     ("Earlier years only", e == "only_earlier_years"), ("Includes target year", e == "includes_target_year"),
     ("No year stated, earlier years only", (a == "no_year") & (e == "only_earlier_years"))]
rows = []
for g, w in G:
    s = x[w]; b, r = s.supported.astype(int), s.ext_supported.astype(int)
    for f, v in (("BACE", b), ("RAGAS", r), ("Difference", r - b)):
        p, l, h, nc = ci(s.company_id, v); rows.append((g, f, len(s), p, l, h, nc))
t = pd.DataFrame(rows, columns=["group", "framework", "n_pairs", "supported_pct", "low_pct", "high_pct", "companies"]); t.to_csv(D / "fig2d.csv", index=False)
old = pd.read_csv(O / "figures_v3/fig2_data/e_identical_claims.csv").merge(t, on=["group", "framework"]); assert len(old) == 9
for c in ("n_pairs", "supported_pct", "low_pct", "high_pct"): assert np.allclose(old[c + "_x"], old[c + "_y"])
dd = t[t.framework == "Difference"].set_index("group")
assert dd.supported_pct.round(1).tolist() == [34.7, 39.6, 11.9, 11.9, 36.9, 19.2, 39.8] and dd.n_pairs.tolist() == [5709, 4692, 522, 495, 4659, 954, 4108]
lp = pd.read_csv(O / "evaluator_gap/tables/literal_pooled_estimates.csv").iloc[2]; z = dd.loc["All identical claims"]; assert np.allclose([-z.high_pct, -z.low_pct], [100 * lp.low, 100 * lp.high])
d, c = m.bace_support_rate_all_dc, m.bace_eccr; hd, hc = d >= d.median(), c >= c.median()
q = pd.DataFrame({k: m[k], "eccr_pct": 100 * c, "dcsr_pct": 100 * d, "quadrant": np.where(hd, "highD", "lowD")}); q["quadrant"] += np.where(hc, "_highE", "_lowE")
assert q.quadrant.value_counts().to_dict() == json.load(open(O / "revision_2026-11-30_eccr_role/eccr_role.json"))["median_split"]
q.to_csv(D / "fig4d.csv", index=False)
T = json.load(open(O / "revision_2026-11-30_temporal_strata/strata.json")); C = json.load(open(O / "revision_2026-11-30_conflation/conflation.json"))
r = [(dg, gr, y, *v) for dg, gr, src in (("Factual boundary distortion", "All DCs", T["all"]), ("Factual boundary distortion", "Structured metrics only", T["only_metric=True"]),
     ("Evidence conflation", "All DCs", {y: C["cand=" + y]["conflation_of_dcs"] for y in ("earlier", "target")})) for y in ("earlier", "target") for v in [src[y]]]
pd.DataFrame(r, columns=["diagnosis", "group", "years", "count", "n", "pct", "low", "high"]).to_csv(D / "fig5c.csv", index=False)
r = [(dg, gr, b, *C[key.format(b)][f]) for gr, key in (("All DCs", "n={}"), ("Narrative", "n,q={},narrative"), ("Quantity stated", "n,q={},quantity"))
     for b in ("2", "3-5", "6-10", ">10") for dg, f in (("Evidence conflation", "conflation_of_dcs"), ("Factual boundary distortion", "fbd_of_dcs"))]
pd.DataFrame(r, columns=["diagnosis", "group", "candidates", "count", "n", "pct", "low", "high"]).to_csv(D / "fig5e.csv", index=False)
print(t.round(1).to_string()); print(q.quadrant.value_counts())
