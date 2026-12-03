# AG-R3 reproducibility capsule: audit of Reynolds & Pan, PLoS Comput Biol 21(12):e1013784

Audit author: Michael Aaron Russell (ORCID 0009-0001-3360-6709, MICHAEL@USAXIOMS.COM).

Folders
- v1_capsule/            table-arithmetic audit: run_audit.py (18 checks), csl_ledger.jsonl (S0-S9), README.md, capsule_manifest.json, SHA256SUMS.txt
- addendum_repo_checks/  static checks of the authors source archive: check_repo.py (11 checks), csl_repo_ledger.jsonl (S10), ADDENDUM_README.md,
                         SHA256SUMS_ADDENDUM.txt, and SNPBench-main.zip (unmodified copy of the authors archive, MIT License, copyright the PAN lab; LICENSE is inside it)
- manuscript/            PLOS-format manuscript v1.1: russell_audit_plos.tex/.pdf, refs.bib, plos2025.bst (rebuild: pdflatex, bibtex, pdflatex, pdflatex)
- SHA256SUMS_ALL.txt     hashes of every file in this package (does not hash itself)

Run (Python 3.8+, standard library only, no network)
    cd v1_capsule && python3 run_audit.py && sha256sum -c SHA256SUMS.txt
    cd ../addendum_repo_checks && python3 check_repo.py SNPBench-main.zip && sha256sum -c SHA256SUMS_ADDENDUM.txt
Both scripts exit 0 when every observed outcome equals its documented expectation.
Package-wide check from this folder: sha256sum -c SHA256SUMS_ALL.txt

Not included: UK Biobank data (access-controlled; not used).
Scope: arithmetic and static-text audit only. Nothing here retrains a model, runs the authors pipeline, or makes any claim about replication on UK Biobank data.
Known state: the v1 ledger S1 still lists FC1, FC2, FC12 as unresolved; the addendum ledger (S10) and manuscript v1.1 supersede that.
