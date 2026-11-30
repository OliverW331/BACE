"""Fig. 5 for BACE_paper_v4: panel a as in figures_v3 (same saved data); b and c from the illustrative examples in
outputs/revision_2026-11-30_example/pool2.json (chosen for illustration, focal claim only). Saved outputs only.
    BACE/.venv/bin/python -B BACE/analysis/figures_v4/prep_fig5.py"""
import json, shutil
from pathlib import Path
import pandas as pd
A = Path(__file__).resolve().parents[1]; O = A / "outputs"; C = A.parent / "results/main_v1/cases"; OUT = O / "figures_v4/fig5_data"
OUT.mkdir(parents=True, exist_ok=True)
for f in ("a_diagnosis_shares.csv", "a_diagnosis_bootstrap.csv"): shutil.copyfile(O / "figures_v3/fig5_data" / f, OUT / f)
pool = json.load(open(O / "revision_2026-11-30_example/pool2.json"))
claims = pd.read_csv(O / "snapshot/claims.csv").set_index(["generation_case_id", "dc_id"])
jl = lambda p: [json.loads(l) for l in open(p) if l.strip()]
rows, ev = [], []
for panel, lab, draw in (("b", "factual_boundary_distortion", 8), ("c", "evidence_conflation", 2)):
    r = pool[lab]["first_12_in_draw_order"][draw - 1]; d = C / r["case"]
    gen = jl(d / "generation/generated_disclosures.jsonl")[0]; case = jl(d / "inputs/generation_cases.jsonl")[0]
    text = next(v for v in gen.values() if isinstance(v, str) and r["quote"] in v)
    assert text.count(r["quote"]) == 1
    dc = next(x for x in jl(d / "bace/dedup/dc_claims.jsonl") if x["dc_id"] == r["dc_id"])
    dia = next(x for x in jl(d / "bace/diagnosis/dc_unsupported_diagnoses.jsonl") if x["dc_claim_id"] == r["dc_id"])
    assert claims.loc[(r["case"], r["dc_id"]), "label"] == lab and dc["dc_text"] == r["dc"]
    rows.append({"panel": panel, "company": gen["company_name"], "target_year": gen["target_reporting_year"], "task_id": gen["task_id"],
                 "task_title": gen["task_title"], "generated_sentence": r["quote"], "dc_id": r["dc_id"], "dc_text": r["dc"], "label": lab,
                 "rationale": dia["rationale"], "selection": f"chosen for illustration, draw {draw} of pool2.json, pool {pool[lab]['pool_size']}"})
    shown = {}
    def walk(o):
        if isinstance(o, dict):
            if o.get("evidence_id") in r["cards"]: shown[o["evidence_id"]] = o
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(case)
    for c in r["cards"]:
        o = shown[c]
        ev.append({"panel": panel, "evidence_id": c, "document_type": o["document_type"], "source_year": o["source_year"], "page": o["page_start"],
                   "prompt_label": o["prompt_label"], "passage": o["retrieval_text"]})
pd.DataFrame(rows).to_csv(OUT / "bc_case_claims.csv", index=False)
pd.DataFrame(ev).to_csv(OUT / "bc_case_evidence.csv", index=False)
print(pd.DataFrame(rows)[["panel", "company", "target_year", "label"]]); print(pd.DataFrame(ev)[["panel", "document_type", "source_year", "page"]])
