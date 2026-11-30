"""Second round: candidate illustrations for Fig. 5b and 5c. Rules fixed before viewing text.
Both: narrative DC of 10-30 words, one source quote, no other DC overlapping that span, no four-digit year in the DC, all candidate cards PDF narrative from earlier years.
fbd: 1-2 candidate ECs, all evidence at least 3 years before the target year. conflation: 2-4 candidate ECs from at least 2 cards.
Order: numpy permutation, seed 20260924 (fbd) and 20260923 (conflation)."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
A = Path(__file__).resolve().parents[1]; O = A / "outputs"; k = "generation_case_id"; C = A.parent / "results/main_v1/cases"
sys.path.insert(0, str(A / "revision_2026-11-29_quantity"))
from classifier import states_quantity
m = pd.read_csv(O / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].set_index(k)
c = pd.read_csv(O / "snapshot/claims.csv"); c = c[c[k].isin(m.index)]; lab = {(a, b): l for a, b, l in zip(c[k], c.dc_id, c.label)}
jl = lambda f: [json.loads(l) for l in open(f) if l.strip()]

P = {"factual_boundary_distortion": [], "evidence_conflation": []}
for case, ty in m.year.items():
    d = C / case / "bace"; ty = int(ty); dc = jl(d / "dedup/dc_claims.jsonl"); ec = {r["ec_id"]: r for r in jl(d / "dedup/ec_claims.jsonl")}
    cand = {r["dc_claim_id"]: r["candidate_ec_ids"] for r in jl(d / "candidates/dc_candidate_ecs.jsonl")}
    sp = {r["dc_id"]: [s for p in r["dc_provenance"] for s in p["source_spans"]] for r in dc}
    for r in dc:
        i = r["dc_id"]; l = lab.get((case, i)); t = r["dc_text"]
        if l not in P or len(sp[i]) != 1 or states_quantity(t) or re.search(r"\b(19|20)\d\d\b", t) or not 10 <= len(t.split()) <= 30 or not sp[i][0].get("end"): continue
        q = sp[i][0]
        if any(j != i and any(x.get("end") and x["start"] < q["end"] and x["end"] > q["start"] for x in xs) for j, xs in sp.items()): continue
        es = cand.get(i, []); cs = {x for e in es for x in ec[e]["evidence_card_ids"]}
        ys = {int(p) for x in cs for p in x.split("::") if re.fullmatch(r"(19|20)\d\d", p)}
        if not cs or not all(x.startswith("pdf_narrative") for x in cs) or max(ys) >= ty: continue
        if l.startswith("fact") and not (len(es) <= 2 and max(ys) <= ty - 3): continue
        if l.startswith("evid") and not (2 <= len(es) <= 4 and len(cs) >= 2): continue
        P[l].append({"case": case, "dc_id": i, "year": ty, "dc": t, "quote": q["quote"], "ecs": [ec[e]["ec_text"] for e in es], "cards": sorted(cs)})
out = {"rule": __doc__}
for l, seed in (("factual_boundary_distortion", 20260924), ("evidence_conflation", 20260923)):
    pool = sorted(P[l], key=lambda r: (r["case"], r["dc_id"])); draw = [pool[j] for j in np.random.default_rng(seed).permutation(len(pool))][:12]
    for n, r in enumerate(draw, 1):
        r["why"] = [x for x in jl(C / r["case"] / "bace/diagnosis/dc_unsupported_diagnoses.jsonl") if x["dc_claim_id"] == r["dc_id"]][0]["rationale"]
        print(f"\n{l[:8]} {n}/{len(pool)} {r['case'].split('__')[3:]}\nDC: {r['dc']}\nQUOTE: {r['quote']}\nECS: {r['ecs']}\nWHY: {r['why']}")
    out[l] = {"pool_size": len(pool), "seed": seed, "first_12_in_draw_order": draw}
(O / "revision_2026-11-30_example/pool2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
