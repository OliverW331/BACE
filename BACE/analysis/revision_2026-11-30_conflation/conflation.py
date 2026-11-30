"""Evidence conflation by candidate evidence. Saved outputs only."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
A = Path(__file__).resolve().parents[1]; O = A / "outputs"; k = "generation_case_id"; C = A.parent / "results/main_v1/cases"
sys.path.insert(0, str(A / "revision_2026-11-29_quantity"))
from classifier import states_quantity
m = pd.read_csv(O / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].set_index(k); assert len(m) == 1798
c = pd.read_csv(O / "snapshot/claims.csv"); c = c[c[k].isin(m.index)].copy(); assert len(c) == 94955
rows = {}
for case, ty in m.year.items():
    d = C / case / "bace"; ty = int(ty); ec = {}
    for l in open(d / "dedup/ec_claims.jsonl"):
        r = json.loads(l); cs = r["evidence_card_ids"]
        ec[r["ec_id"]] = ({int(p) for x in cs for p in x.split("::") if re.fullmatch(r"(19|20)\d\d", p)}, {x.split("::")[0] for x in cs}, set(cs))
    for l in open(d / "candidates/dc_candidate_ecs.jsonl"):
        r = json.loads(l); i = r["candidate_ec_ids"]
        ys = set().union(*[ec[e][0] for e in i]) if i else set(); ts = set().union(*[ec[e][1] for e in i]) if i else set()
        rows[(case, r["dc_claim_id"])] = ("none" if not ys else "target" if ty in ys else "earlier", "+".join(sorted(ts)), len(i), len({x for e in i for x in ec[e][2]}))
x = [rows[(a, b)] for a, b in zip(c[k], c.dc_id)]
c["cand"] = [r[0] for r in x]; c["types"] = [r[1] for r in x]; c["nc"] = [r[2] for r in x]
c["f"] = c.label == "factual_boundary_distortion"; c["q"] = np.where(c.dc_text.map(states_quantity), "quantity", "narrative")
c["co"] = c[k].map(m.company_id); co = sorted(c.co.unique()); assert len(co) == 30; p = np.random.default_rng(20260921).integers(0, 30, size=(2000, 30))
c["ncard"] = [r[3] for r in x]; c["e"] = c.label == "evidence_conflation"; c["s"] = c.label.isin(["direct", "inferred"])
out = {}; c = c[c.nc > 0]; c["n"] = pd.cut(c.nc, [0, 1, 2, 5, 10, 999], labels=["1", "2", "3-5", "6-10", ">10"])
c["cards"] = pd.cut(c.ncard, [0, 1, 2, 4, 999], labels=["1", "2", "3-4", "5+"])
def stat(g, col):
    s = g.groupby("co")[col].agg(["sum", "count"]).reindex(co, fill_value=0).to_numpy(); b = s[p, 0].sum(1) / np.maximum(s[p, 1].sum(1), 1)
    return [int(s[:, 0].sum()), int(s[:, 1].sum()), 100 * s[:, 0].sum() / s[:, 1].sum(), *(100 * np.quantile(b, [.025, .975]))]
def add(name, g): out[name] = {"conflation_of_dcs": stat(g, "e"), "fbd_of_dcs": stat(g, "f"), "support_of_dcs": stat(g, "s"), "conflation_of_unsupported": stat(g[~g.s], "e")}
add("all", c)
for v in ("n", "cards", "q", "cand"):
    for n, g in c.groupby(v, observed=True): add(f"{v}={n}", g)
for (n, w), g in c.groupby(["n", "q"], observed=True): add(f"n,q={n},{w}", g)
for (n, w), g in c.groupby(["n", "cards"], observed=True): add(f"n,cards={n},{w}", g)
(O / "revision_2026-11-30_conflation/conflation.json").write_text(json.dumps(out, indent=1))
for a, b in out.items(): print(a, {i: [round(float(z), 1) for z in j] for i, j in b.items()})
