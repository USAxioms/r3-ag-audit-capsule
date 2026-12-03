# Audit Deep Learning

Reproducible verification capsule containing CSL ledgers, SHA-256 checksum manifests, audit runners, and addendum repository checks including `SNPBench-main.zip`[span_0](start_span)[span_0](end_span).

## Repository Layout

* `README_INDEX.md` and `SHA256SUMS_ALL.txt` — top-level capsule index and aggregate checksum verification
* `v1_capsule/` — primary audit runner (`run_audit.py`), CSL ledger (`csl_ledger.jsonl`), manifest (`capsule_manifest.json`), checksums (`SHA256SUMS.txt`), and module README
* `addendum_repo_checks/` — repository validation script (`check_repo.py`), repo ledger (`csl_repo_ledger.jsonl`), `SNPBench-main.zip`, addendum checksums (`SHA256SUMS_ADDENDUM.txt`), and addendum README
* `manuscript/` — supporting manuscript and bibliographic files (`russell_audit_plos.tex`, `russell_audit_plos.pdf`, `refs.bib`, `plos2025.bst`)[span_1](start_span)[span_1](end_span)

## Running Verification

1. Verify aggregate file integrity from the capsule root using `SHA256SUMS_ALL.txt`[span_2](start_span)[span_2](end_span).
2. Run the primary audit script in `v1_capsule/run_audit.py` against `v1_capsule/csl_ledger.jsonl` and `v1_capsule/capsule_manifest.json`[span_3](start_span)[span_3](end_span).
3. Run the addendum repository check in `addendum_repo_checks/check_repo.py` against `addendum_repo_checks/csl_repo_ledger.jsonl` and `addendum_repo_checks/SNPBench-main.zip`[span_4](start_span)[span_4](end_span).
