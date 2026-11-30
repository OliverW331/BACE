"""Recompute claim-type results with quantity_rules_v2 (frozen 2026-11-29). Saved outputs only.
    BACE/.venv/bin/python -B BACE/analysis/revision_2026-11-29_quantity/compute.py
"""
import hashlib, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from classifier import states_quantity
SHA = "e29a8fd3957c132df7bff6f61efe974ce5a3490e9119bfffe190bf8d360ff022"
assert hashlib.sha256((HERE / "quantity_rules_v2.json").read_bytes()).hexdigest() == SHA
O = HERE.parent / "outputs"; OUT = O / "revision_2026-11-29_quantity"
m = pd.read_csv(O / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete]
c = pd.read_csv(O / "snapshot/claims.csv").merge(m[["generation_case_id", "company_id"]]); assert len(c) == 94955
c["sup"] = c.label.isin(["direct", "inferred"]).astype(int); c["quant"] = c.dc_text.map(states_quantity)
def reps(g):
    s = g.groupby("company_id")["sup"].agg(["sum", "count"]).sort_index().to_numpy()
    p = np.random.default_rng(20260921).integers(0, len(s), size=(2000, len(s)))
    return 100 * s[p, 0].sum(1) / s[p, 1].sum(1)
rows, draws = [], []
for lev, lab in [(True, "Quantity stated"), (False, "No quantity stated")]:
    g = c[c.quant == lev]; r = reps(g); u = int((1 - g["sup"]).sum())
    rows.append({"group": lab, "dcs": len(g), "supported_pct": 100 * g["sup"].mean(), "low_pct": np.quantile(r, .025), "high_pct": np.quantile(r, .975),
      "direct_pct": 100 * (g.label == "direct").mean(), "inferred_pct": 100 * (g.label == "inferred").mean(),
      "unsupported_dcs": u, "share_of_dcs_pct": 100 * len(g) / 94955, "share_of_unsupported_pct": 100 * u / 42646})
    draws.append(pd.DataFrame({"group": lab, "replicate_pct": r}))
t = pd.DataFrame(rows); t.to_csv(OUT / "quantity_support_v2.csv", index=False); pd.concat(draws).to_csv(OUT / "quantity_bootstrap_v2.csv", index=False)
diff = draws[0].replicate_pct - draws[1].replicate_pct
print(t.T.to_string()); print("gap", t.supported_pct[0] - t.supported_pct[1], np.quantile(diff, [.025, .975]))
# Fig. 2e: pair years with pattern widened to 19xx-20xx
p = pd.read_csv(O / "revision_2026-11/01_exact_pairs_ragas.csv")
Y = re.compile(r"(?<!\d)(?<!\d[.,])(?:19|20)\d\d(?![\d%]|[.,]\d)"); tgt = p.generation_case_id.str.extract(r"__(20[12]\d)__")[0]
p["y2"] = ["target_year" if a in s else ("other_year_only" if s else "no_year") for a, s in zip(tgt, p.dc_text.map(lambda x: set(Y.findall(x))))]
print(p.groupby(["year_in_text", "y2"]).size()); print(p.groupby("y2").apply(lambda g: (len(g), 100 * (g.ext_supported.mean() - g.supported.mean()))))
a = pd.concat([c[c.quant == v].sample(n, random_state=20261129).assign(v2=v) for v, n in [(True, 60), (False, 60)]])
a[["generation_case_id", "dc_id", "dc_text", "v2"]].to_csv(OUT / "audit_sample_frozen_v2.csv", index=False)
