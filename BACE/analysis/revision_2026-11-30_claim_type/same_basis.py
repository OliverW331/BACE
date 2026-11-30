"""Pooled DC support by topic and task, and by claim type within task. Same basis (pooled DCs). Saved outputs only."""
import json, sys
from pathlib import Path
import pandas as pd
A = Path(__file__).resolve().parents[1]; O = A / "outputs"; k = "generation_case_id"
m = pd.read_csv(O / "snapshot/metrics.csv"); m = m[m.bace_complete & m.ragchecker_complete & m.ragas_complete].set_index(k)
c = pd.read_csv(O / "snapshot/claims.csv"); c = c[c[k].isin(m.index)].copy(); assert len(c) == 94955
sys.path.insert(0, str(A / "revision_2026-11-29_quantity"))
import classifier
fn = [getattr(classifier, n) for n in dir(classifier) if n in ("is_quantity", "classify", "has_quantity", "quantity")]
print([n for n in dir(classifier) if not n.startswith("_")])
c["task"] = c[k].map(m.task_id); c["topic"] = c.task.str.split("-").str[0]; c["s"] = c.label.isin(["direct", "inferred"])
out = {"topic": (100 * c.groupby("topic").s.mean()).to_dict(), "task": (100 * c.groupby("task").s.mean()).to_dict()}
print(json.dumps(out, indent=1))
(O / "revision_2026-11-30_claim_type/pooled_topic_task.json").write_text(json.dumps(out, indent=1))
from classifier import states_quantity
c["q"] = c.dc_text.map(states_quantity)
w = {}
for t, g in c.groupby("task"): w[t] = {"n_quant": int(g.q.sum()), "quant": 100 * g[g.q].s.mean(), "narr": 100 * g[~g.q].s.mean(), "gap": 100 * (g[g.q].s.mean() - g[~g.q].s.mean())}
for t, g in c.groupby("topic"): w["topic_" + t] = {"n_quant": int(g.q.sum()), "gap": 100 * (g[g.q].s.mean() - g[~g.q].s.mean()), "narr": 100 * g[~g.q].s.mean(), "quant": 100 * g[g.q].s.mean()}
(O / "revision_2026-11-30_claim_type/gap_within.json").write_text(json.dumps(w, indent=1)); print(json.dumps(w, indent=0))
