# BACE derived-data release (release_v1_1)

`release_v1_1` adds one table to [`release_v1`](../release_v1/README.md), whose tables are unchanged. It was exported from the saved run outputs by `BACE/analysis/release_v1_1/export_release.py`; `manifest.json` records its row count, columns and SHA-256 checksum.

| File | Rows | Content |
|---|---:|---|
| `candidate_evidence.csv.gz` | 94,955 | Candidate evidence claims (ECs) selected for each deduplicated disclosure claim (DC) before support assessment, one row per DC |

Columns: `generation_case_id`, `dc_id`, `candidate_count` and `candidate_ec_ids` (joined with `;`; empty for the 1,911 DCs without candidates). Identifiers refer to `disclosure_claims` and `evidence_claims` in `release_v1`.

CC BY 4.0 (see `DATA_LICENSE.md` in the repository).
