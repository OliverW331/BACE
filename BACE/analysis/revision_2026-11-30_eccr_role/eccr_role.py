"""Does ECCR carry information beyond DCSR? Saved outputs only; no model calls."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
A = Path(__file__).resolve().parents[1] / "outputs"; OUT = A / "revision_2026-11-30_eccr_role"; R = A / "release_v1"; k = "generation_case_id"
m = pd.read_csv(A / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].set_index(k)
d, e = m.bace_support_rate_all_dc, m.bace_eccr; out = {"n": len(m)}
rho = lambda a, b: float(spearmanr(a, b)[0])
out["rho"] = {"eccr_dcsr": rho(e, d), "eccr_ragchecker": rho(e, m.ragchecker_faithfulness), "eccr_ragas": rho(e, m.ragas_faithfulness),
  "eccr_n_ec": rho(e, m.bace_ec_count), "eccr_n_dc": rho(e, m.bace_dc_count), "eccr_dc_per_ec": rho(e, m.bace_dc_count / m.bace_ec_count), "dcsr_n_ec": rho(d, m.bace_ec_count),
  "within_company_mean": float(np.mean([rho(g.bace_eccr, g.bace_support_rate_all_dc) for _, g in m.groupby("company_id")])), "within_task_mean": float(np.mean([rho(g.bace_eccr, g.bace_support_rate_all_dc) for _, g in m.groupby("task_id")]))}
def partial(x, y, z):
    Z = np.column_stack([np.ones(len(x))] + [rankdata(v) for v in z]); res = lambda v: rankdata(v) - Z @ np.linalg.lstsq(Z, rankdata(v), rcond=None)[0]
    return float(np.corrcoef(res(x), res(y))[0, 1])
out["partial_rho_eccr_dcsr_given_ec_dc_counts"] = partial(e, d, [m.bace_ec_count, m.bace_dc_count])
q = lambda v: pd.qcut(v, 4, labels=[1, 2, 3, 4])
out["crosstab_dcsrQ_by_eccrQ"] = pd.crosstab(q(d), q(e)).values.tolist()
hi, lo = d >= d.median(), e < e.median()
out["median_split"] = {"highD_highE": int((hi & ~lo).sum()), "highD_lowE": int((hi & lo).sum()), "lowD_highE": int((~hi & ~lo).sum()), "lowD_lowE": int((~hi & lo).sum())}
s = pd.read_csv(R / "support_sets.csv.gz"); ec = pd.read_csv(R / "evidence_claims.csv.gz"); s["ec_id"] = s.ec_ids.str.split(";"); x = s.explode("ec_id")
u = x.drop_duplicates([k, "ec_id"])[[k, "ec_id"]].assign(used=1); ec = ec.merge(u, how="left").fillna({"used": 0})
out["used_per_case"] = {"ec_median": float(m.bace_ec_count.median()), "used_median": float(m.bace_used_ec_count.median()), "dc_median": float(m.bace_dc_count.median())}
n = x.groupby([k, "ec_id"]).dc_id.nunique(); out["dcs_per_used_ec"] = {"mean": float(n.mean()), "share_one": float((n == 1).mean())}
top = n.reset_index(name="n").sort_values([k, "n"], ascending=[True, False]); g = top.groupby(k); out["top_5_ec_share_of_dc_links"] = float((g.head(5).groupby(k).n.sum() / g.n.sum()).median())
ec["cards"] = ec.evidence_card_ids.str.split(";"); c = ec.explode("cards").groupby([k, "cards"]).used.max().reset_index()
out["cards_with_any_used_ec"] = float(c.groupby(k).used.mean().mean()); c["t"] = c.cards.str.split("::").str[0]; out["cards_by_type"] = c.groupby("t").used.mean().to_dict()
single = ec[~ec.evidence_types.str.contains(";")]; out["ec_by_type"] = {t: [int(len(v)), float(v.used.mean())] for t, v in single.groupby("evidence_types")}
ec["n_dc_hi"] = 0; (OUT / "eccr_role.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
