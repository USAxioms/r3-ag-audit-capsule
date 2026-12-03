# Addendum v1.1: static checks of SNPBench-main.zip against the paper

Leaves capsule v1 files and hashes unchanged. Adds check_repo.py and csl_repo_ledger.jsonl (state S10).

Scope: reads source TEXT of the archive (SHA-256 pinned in check_repo.py). Executes no repo code, trains nothing, uses no UKB data.
It cannot say whether the authors' actual runs used these defaults: run configs and utils.py are not in the archive.

Run (place SNPBench-main.zip beside the script, or pass its path):
    python3 check_repo.py SNPBench-main.zip      # expect: RESULT: PASS, exit 0
Verify: sha256sum -c SHA256SUMS_ADDENDUM.txt

Reading the output: holds=False with expect=False = documented discrepancy or gap reproduced; holds=True with expect=True = verified match.
Files: check_repo.py, csl_repo_ledger.jsonl, ADDENDUM_README.md, SHA256SUMS_ADDENDUM.txt (does not hash itself).
