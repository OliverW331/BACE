"""Evidence participation by source age and its relation to disclosure support (2026-11-27).

Saved outputs only (release_v1 tables and snapshot/metrics.csv); no model calls.
Writes to BACE/analysis/outputs/revision_2026-11-27_eccr/. Bootstrap as in the main
report: company clusters, 2,000 draws, numpy default_rng(20260921).

An EC participates if it appears in at least one accepted support set of its case (the
ECCR numerator). Source age = target year minus the latest source year of the EC
(1,343 ECs drawn from cards of several years take the most recent). ECs from cards of
more than one type (1.8%) are counted in the all-EC rows and as their own type.

    BACE/.venv/bin/python -B BACE/analysis/revision_2026-11-27_eccr/eccr_age.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[3]
SNAP = ROOT / "BACE/analysis/outputs/snapshot"
REL = ROOT / "BACE/analysis/outputs/release_v1"
OUT = ROOT / "BACE/analysis/outputs/revision_2026-11-27_eccr"
OUT.mkdir(parents=True, exist_ok=True)
SEED, DRAWS = 20260921, 2000
TYPES = {"csv_metric": "Structured metric", "narrative": "PDF narrative passage", "pdf_table_row": "PDF table row"}

m = pd.read_csv(SNAP / "metrics.csv")
m = m[(m.bace_complete == True) & (m.ragchecker_complete == True) & (m.ragas_complete == True)].copy()
assert len(m) == 1798
companies = sorted(m.company_id.unique())
pos = np.random.default_rng(SEED).integers(0, len(companies), size=(DRAWS, len(companies)))


def ratio_boot(df, num, den=None):
    """Pooled ratio sum(num)/sum(den) with company-cluster bootstrap (den defaults to row count)."""
    g = df.assign(_n=df[num].astype(float), _d=1.0 if den is None else df[den].astype(float)) \
          .groupby("company_id")[["_n", "_d"]].sum().reindex(companies, fill_value=0.0)
    n, d = g._n.to_numpy(), g._d.to_numpy()
    r = n[pos].sum(1) / d[pos].sum(1)
    return 100 * n.sum() / d.sum(), *(100 * np.quantile(r, [0.025, 0.975]))


ec = pd.read_csv(REL / "evidence_claims.csv.gz")
ss = pd.read_csv(REL / "support_sets.csv.gz")
assert len(ec) == 224611 and len(ss) == 117509
used = ss.assign(ec_id=ss.ec_ids.str.split(";")).explode("ec_id")[["generation_case_id", "ec_id"]].drop_duplicates()
used["participates"] = True
ec = ec.merge(used, on=["generation_case_id", "ec_id"], how="left").fillna({"participates": False})
ec = ec.merge(m[["generation_case_id", "company_id"]], on="generation_case_id")
assert len(ec) == 224611 and ec.participates.sum() == len(used)
ec["target_year"] = ec.generation_case_id.str.extract(r"__(\d{4})__", expand=False).astype(int)
ec["source_age"] = ec.target_year - ec.source_years.astype(str).str.split(";").map(lambda l: max(int(x) for x in l))
ec["type"] = ec.evidence_types.map(TYPES).fillna("Several card types")
assert ec.source_age.between(0, 4).all()
assert set(ec.loc[ec.source_age == 0, "type"]) == {"Structured metric"}

# consistency with the reported ECCR
per = ec.groupby("generation_case_id").agg(ecs=("ec_id", "size"), used=("participates", "sum"))
chk = m.set_index("generation_case_id")[["bace_ec_count", "bace_used_ec_count", "bace_eccr"]].join(per)
assert (chk.ecs == chk.bace_ec_count).all() and (chk.used == chk.bace_used_ec_count).all()
assert np.allclose(chk.used / chk.ecs, chk.bace_eccr) and round(100 * chk.bace_eccr.mean(), 1) == 34.3

# 1. participation by source age, all ECs and by card type
rows = []
for typ, sub in [("All ECs", ec)] + [(t, ec[ec.type == t]) for t in list(TYPES.values()) + ["Several card types"]]:
    for age, g in sub.groupby("source_age"):
        est, lo, hi = ratio_boot(g, "participates")
        rows.append({"type": typ, "source_age": int(age), "ecs": len(g), "participating_ecs": int(g.participates.sum()),
                     "share_of_all_ecs_pct": 100 * len(g) / len(ec), "participation_pct": est, "low_pct": lo, "high_pct": hi})
age = pd.DataFrame(rows)
age.to_csv(OUT / "01_participation_by_age.csv", index=False)

# 2. disclosure support by ECCR quartile, and rank correlation
d = m[["generation_case_id", "company_id", "bace_eccr", "bace_support_rate_all_dc"]].copy()
d["eccr_quartile"] = pd.qcut(d.bace_eccr, 4, labels=["Q1 (lowest)", "Q2", "Q3", "Q4 (highest)"])

q = []
for lab, g in d.groupby("eccr_quartile", observed=True):
    est, lo, hi = ratio_boot(g, "bace_support_rate_all_dc")
    q.append({"eccr_quartile": lab, "disclosures": len(g), "eccr_min_pct": 100 * g.bace_eccr.min(),
              "eccr_max_pct": 100 * g.bace_eccr.max(), "mean_eccr_pct": 100 * g.bace_eccr.mean(),
              "mean_support_pct": est, "low_pct": lo, "high_pct": hi})
pd.DataFrame(q).to_csv(OUT / "02_support_by_eccr_quartile.csv", index=False)
idx = {c: np.flatnonzero(d.company_id.to_numpy() == c) for c in companies}
rho = spearmanr(d.bace_eccr, d.bace_support_rate_all_dc).statistic
x, y = d.bace_eccr.to_numpy(), d.bace_support_rate_all_dc.to_numpy()
rb = np.array([spearmanr(x[ii], y[ii]).statistic for ii in
               (np.concatenate([idx[companies[k]] for k in p]) for p in pos)])
pd.DataFrame([{"statistic": "spearman_eccr_vs_support_rate", "disclosures": len(d), "estimate": rho,
               "low": np.quantile(rb, 0.025), "high": np.quantile(rb, 0.975)}]).to_csv(
    OUT / "03_rank_correlation.csv", index=False)
print(age.round(1).to_string()); print(pd.DataFrame(q).round(1).to_string()); print("rho", rho, np.quantile(rb, [0.025, .975]))
