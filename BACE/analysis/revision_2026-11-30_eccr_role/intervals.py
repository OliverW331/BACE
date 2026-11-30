"""Company-cluster bootstrap intervals for the ECCR role analysis. Saved outputs only."""
import json
from pathlib import Path
import numpy as np, pandas as pd
A = Path(__file__).resolve().parents[1] / "outputs"; OUT = A / "revision_2026-11-30_eccr_role"; R = A / "release_v1"; k = "generation_case_id"
m = pd.read_csv(A / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].copy(); assert len(m) == 1798
def ci(co, v):
    s = pd.DataFrame({"c": np.asarray(co), "v": np.asarray(v, float)}).groupby("c").v.agg(["sum", "count"]).sort_index().to_numpy()
    p = np.random.default_rng(20260921).integers(0, len(s), size=(2000, len(s))); r = s[p, 0].sum(1) / s[p, 1].sum(1)
    return {"n": int(s[:, 1].sum()), "count": int(s[:, 0].sum()), "pct": 100 * s[:, 0].sum() / s[:, 1].sum(), "low": 100 * np.quantile(r, .025), "high": 100 * np.quantile(r, .975)}
d, e = m.bace_support_rate_all_dc, m.bace_eccr; out = {"medians": [d.median(), e.median()], "ties_at_median": [int((d == d.median()).sum()), int((e == e.median()).sum())]}
hd, he = d >= d.median(), e >= e.median()
out["opposite_sides"] = ci(m.company_id, hd != he); out["highD_lowE"] = ci(m.company_id, hd & ~he); out["lowD_highE"] = ci(m.company_id, ~hd & he)
hs, es = d > d.median(), e > e.median(); out["opposite_strict_gt"] = ci(m.company_id, hs != es)
dq, eq = d.groupby(m.task_id).transform("median"), e.groupby(m.task_id).transform("median"); out["opposite_within_task_medians"] = ci(m.company_id, (d >= dq) != (e >= eq))
out["opposite_means"] = ci(m.company_id, (d >= d.mean()) != (e >= e.mean()))
t = lambda v, a, b: (v >= v.quantile(a)) if b else (v <= v.quantile(a))
out["topthirdD_bottomthirdE"] = ci(m.company_id, t(d, 2/3, 1) & t(e, 1/3, 0)); out["bottomthirdD_topthirdE"] = ci(m.company_id, t(d, 1/3, 0) & t(e, 2/3, 1))
ec = pd.read_csv(R / "evidence_claims.csv.gz"); s = pd.read_csv(R / "support_sets.csv.gz"); s["ec_id"] = s.ec_ids.str.split(";")
u = s.explode("ec_id")[[k, "ec_id"]].drop_duplicates().assign(used=1); ec = ec.merge(u, how="left").fillna({"used": 0}).merge(m[[k, "company_id"]])
assert len(ec) == 224611
for ty, g in ec[~ec.evidence_types.str.contains(";")].groupby("evidence_types"): out["EC_" + ty] = ci(g.company_id, g.used)
(OUT / "intervals.json").write_text(json.dumps(out, indent=1))
for a, b in out.items(): print(a, b)
