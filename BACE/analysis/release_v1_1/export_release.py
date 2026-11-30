"""Export candidate_evidence, the table that release_v1_1 adds to the derived-data release release_v1.

Read-only with respect to the experiment: it reads results/main_v1/cases/* and the released tables of release_v1, and
writes only to analysis/outputs/release_v1_1/. Run from the repo root:
    BACE/.venv/bin/python -B BACE/analysis/release_v1_1/export_release.py
"""
import csv, gzip, hashlib, io, json
from collections import defaultdict
from pathlib import Path

BACE = Path(__file__).resolve().parents[2]
CASES, V1, OUT = BACE / "results/main_v1/cases", BACE / "analysis/outputs/release_v1", BACE / "analysis/outputs/release_v1_1"
COLS = ["generation_case_id", "dc_id", "candidate_count", "candidate_ec_ids"]


def table(name):
    return csv.DictReader(gzip.open(V1 / f"{name}.csv.gz", "rt", encoding="utf-8", newline=""))


def main():
    ecs, dcs, sets = defaultdict(set), [], defaultdict(set)
    for r in table("evidence_claims"):
        ecs[r["generation_case_id"]].add(r["ec_id"])
    for r in table("support_sets"):
        sets[r["generation_case_id"], r["dc_id"]] |= set(r["ec_ids"].split(";"))
    for r in table("disclosure_claims"):
        dcs.append((r["generation_case_id"], r["dc_id"]))
    count = {(r["generation_case_id"], r["dc_id"]): int(r["candidate_count"])
             for r in csv.DictReader(open(BACE / "analysis/outputs/snapshot/claims.csv", encoding="utf-8"))}
    cand = {}
    for cid in sorted(ecs):
        for line in open(CASES / cid / "bace/candidates/dc_candidate_ecs.jsonl", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                assert (cid, r["dc_claim_id"]) not in cand
                cand[cid, r["dc_claim_id"]] = r["candidate_ec_ids"]
    assert set(cand) == set(dcs) == set(count) and len(dcs) == 94955
    rows = []
    for key in dcs:
        c = cand[key]
        assert len(set(c)) == len(c) == count[key] and set(c) <= ecs[key[0]] and sets.get(key, set()) <= set(c), key
        rows.append((*key, len(c), ";".join(c)))
    assert sum(r[2] == 0 for r in rows) == 1911
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "candidate_evidence.csv.gz"
    with gzip.GzipFile(path, "wb", mtime=0) as raw, io.TextIOWrapper(raw, encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(rows)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    manifest = {"release": "release_v1_1", "adds_to": "release_v1", "source_run": "results/main_v1", "builder": "BACE/analysis/release_v1_1/export_release.py",
                "builder_sha256": sha(__file__), "tables": {"candidate_evidence.csv.gz": {"rows": len(rows), "columns": COLS, "sha256": sha(path)}}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("written", len(rows), "rows;", sum(r[2] for r in rows), "candidate links")


if __name__ == "__main__":
    main()
