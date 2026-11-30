"""Data preparation for Fig. 4 (evidence side; saved outputs only; no model calls).

Writes the per-panel Source Data to BACE/analysis/outputs/figures_v3/fig4_data/.
  a  disclosure-level ECCR (from fig3_data, written by prep_fig3.py)
  b  EC participation by source age and card type   } from revision_2026-11-27_eccr,
  c  disclosure support by ECCR quartile, Spearman rho } written by eccr_age.py

    BACE/.venv/bin/python -B BACE/analysis/revision_2026-11-27_eccr/eccr_age.py
    BACE/.venv/bin/python -B BACE/analysis/figures_v3/prep_fig3.py
    BACE/.venv/bin/python -B BACE/analysis/figures_v3/prep_fig4.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
F3 = ROOT / "BACE/analysis/outputs/figures_v3/fig3_data"
REV = ROOT / "BACE/analysis/outputs/revision_2026-11-27_eccr"
OUT = ROOT / "BACE/analysis/outputs/figures_v3/fig4_data"
OUT.mkdir(parents=True, exist_ok=True)

bd = pd.read_csv(F3 / "bd_disclosure_metrics.csv")
assert len(bd) == 1798
bd[[c for c in bd.columns if c != "support_pct"]].to_csv(OUT / "a_eccr.csv", index=False)
s = pd.read_csv(F3 / "bd_summary.csv").query("metric == 'eccr'")
assert len(s) == 1 and round(float(s.mean_pct.iloc[0]), 1) == 34.3
s.to_csv(OUT / "a_eccr_summary.csv", index=False)

age = pd.read_csv(REV / "01_participation_by_age.csv")
assert age.query("type == 'All ECs'").ecs.sum() == 224611
age.to_csv(OUT / "b_participation_by_age.csv", index=False)
q = pd.read_csv(REV / "02_support_by_eccr_quartile.csv")
assert q.disclosures.sum() == 1798
q.to_csv(OUT / "c_support_by_eccr_quartile.csv", index=False)
pd.read_csv(REV / "03_rank_correlation.csv").to_csv(OUT / "c_rank_correlation.csv", index=False)
print("written", OUT)
