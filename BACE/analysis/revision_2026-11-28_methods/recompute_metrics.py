"""Recompute DCSR and ECCR of all 1,798 disclosures from released claim and support tables; compare with snapshot/metrics.csv."""
import json
from pathlib import Path
import numpy as np, pandas as pd
O = Path(__file__).resolve().parents[1] / "outputs"; R = O / "release_v1"; k = "generation_case_id"
d = pd.read_csv(R / "disclosure_claims.csv.gz"); e = pd.read_csv(R / "evidence_claims.csv.gz"); s = pd.read_csv(R / "support_sets.csv.gz")
dcsr = d.bace_label.isin(["direct", "inferred"]).groupby(d[k]).mean()
s["ec"] = s.ec_ids.str.split(";"); u = s.explode("ec").drop_duplicates([k, "ec"]).groupby(k).size()
eccr = (u.reindex(dcsr.index).fillna(0) / e.groupby(k).size())
m = pd.read_csv(O / "snapshot/metrics.csv").set_index(k).loc[dcsr.index]
r = {"n": len(m), "dcsr_mismatch": int((~np.isclose(m.bace_support_rate_all_dc, dcsr)).sum()), "eccr_mismatch": int((~np.isclose(m.bace_eccr, eccr.loc[m.index])).sum())}
(O / "revision_2026-11-28_methods").mkdir(exist_ok=True); (O / "revision_2026-11-28_methods/08_recompute.json").write_text(json.dumps(r)); print(r)
