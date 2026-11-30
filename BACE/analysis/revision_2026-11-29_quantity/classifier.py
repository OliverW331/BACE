import json, re, unicodedata
from pathlib import Path
R = json.loads((Path(__file__).parent / "quantity_rules_v2.json").read_text())
P = [re.compile(p) for p in R["remove_patterns_in_order"]]; Q = re.compile(R["quantity_pattern"])
def residual(t):
    t = " ".join(unicodedata.normalize("NFKC", str(t)).casefold().split())
    for p in P: t = p.sub(" ", t)
    return " ".join(t.split())
def states_quantity(t): return bool(Q.search(residual(t)))
def hit(t):
    m = Q.search(residual(t)); return m.group() if m else ""
