"""FBD rate by candidate-evidence years, within claim type and within candidate card type. Saved outputs only."""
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
        ec[r["ec_id"]] = ({int(p) for x in cs for p in x.split("::") if re.fullmatch(r"(19|20)\d\d", p)}, {x.split("::")[0] for x in cs})
    for l in open(d / "candidates/dc_candidate_ecs.jsonl"):
        r = json.loads(l); i = r["candidate_ec_ids"]
        ys = set().union(*[ec[e][0] for e in i]) if i else set(); ts = set().union(*[ec[e][1] for e in i]) if i else set()
        rows[(case, r["dc_claim_id"])] = ("none" if not ys else "target" if ty in ys else "earlier", "+".join(sorted(ts)), len(i))
x = [rows[(a, b)] for a, b in zip(c[k], c.dc_id)]
c["cand"] = [r[0] for r in x]; c["types"] = [r[1] for r in x]; c["nc"] = [r[2] for r in x]
c["f"] = c.label == "factual_boundary_distortion"; c["q"] = np.where(c.dc_text.map(states_quantity), "quantity", "narrative")
c["y"] = c.dc_text.map(lambda s: {int(v) for v in re.findall(r"\b(19[89]\d|20[0-3]\d)\b", s)})
ty = c[k].map(m.year).astype(int); c["yr"] = ["none" if not y else "target" if t in y else "other" for y, t in zip(c.y, ty)]
c["metric"] = ["csv" in t for t in c.types]; c["only_metric"] = ["pdf" not in t and bool(t) for t in c.types]
c["nb"] = pd.cut(c.nc, [0, 2, 5, 10, 999], labels=["1-2", "3-5", "6-10", ">10"])
c["co"] = c[k].map(m.company_id); co = sorted(c.co.unique()); p = np.random.default_rng(20260921).integers(0, 30, size=(2000, 30))
c = c[c.cand != "none"]; out = {"type_values": c.types.value_counts().to_dict()}
def stat(g):
    o = {}; b = {}
    for n in ("earlier", "target"):
        s = g[g.cand == n].groupby("co").f.agg(["sum", "count"]).reindex(co, fill_value=0).to_numpy(); o[n] = [int(s[:, 0].sum()), int(s[:, 1].sum())]
        if not o[n][1]: continue
        b[n] = s[p, 0].sum(1) / np.maximum(s[p, 1].sum(1), 1); o[n] += [100 * o[n][0] / o[n][1], *(100 * np.quantile(b[n], [.025, .975]))]
    if len(b) == 2: o["diff"] = [o["earlier"][2] - o["target"][2], *(100 * np.quantile(b["earlier"] - b["target"], [.025, .975]))]
    return o
out["all"] = stat(c)
for v in ("q", "yr", "metric", "only_metric", "nb"):
    for n, g in c.groupby(v, observed=True): out[f"{v}={n}"] = stat(g)
for n, g in c.groupby(["q", "yr"]): out["q,yr=" + ",".join(n)] = stat(g)
(O / "revision_2026-11-30_temporal_strata/strata.json").write_text(json.dumps(out, indent=1))
for a, b in out.items(): print(a, {i: [round(float(z), 1) for z in j] for i, j in b.items()} if a != "type_values" else b)
