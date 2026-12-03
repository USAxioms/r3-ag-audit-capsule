# Reproducibility Capsule: audit of Reynolds & Pan, PLoS Comput Biol 21(12):e1013784 (doi:10.1371/journal.pcbi.1013784)

Author of audit: Michael Aaron Russell (ORCID 0009-0001-3360-6709, MICHAEL@USAXIOMS.COM), FAITH / USAxioms.

## What this capsule does and does not do
- DOES: recompute, from table values transcribed from the target PDF, the recall, ensemble-consistency and composite numbers
  (Tables 1-4), test 6 prose claims against the paper's own tables, and test the feature counts implied by Tables 1 and 2.
- DOES NOT: retrain any DNN, access UK Biobank data (access-controlled), or run the authors' code (github.com/thepanlab/SNPBench was not fetched).
  Therefore it makes NO claim about whether the paper's experiments would replicate on UKB data.

## Requirements
Python 3.8 or later, standard library only. No network, no GPU, no data download. Runtime under 2 seconds.

## Run
    python3 run_audit.py            # writes csl_ledger.jsonl next to the script; prints the check table
    echo $?                         # expect 0

Exit 0 means every check's observed outcome equals its documented expected outcome. A "baseline" check with holds=False and
expect=False is a REPRODUCED FAILURE of the target's claim (this is the intended outcome). A "refined" check with holds=True
and expect=True is a VERIFIED part of the proving claim.

## Expected output (abridged to the verdict lines; full table has 18 checks B0,B1,B2,T1-T6,P1-P8,O1)
    baseline failures reproduced (holds=False as documented): ['B0','B1','B2','T1','T2','T3','T4','T5','T6']
    refined claims verified: ['P1','P2','P3','P4','P5','P6','P7','P8','O1']
    ledger: csl_ledger.jsonl (10 states)
    RESULT: PASS (all observed outcomes match documented expectations)
Key numbers: B1 recall real SNPs 552600 vs precision implied 585126-585127; B2 max|diff| 0.020507; P2 tau 0.4279, max|diff| 4.8e-05;
P3 max|diff| 1.6e-05; P6 recall delta 0.1575, precision delta 0.06155.

## Verify file integrity (after a fresh run the regenerated csl_ledger.jsonl must be byte-identical)
    sha256sum -c SHA256SUMS.txt
    python3 -c "import hashlib,sys;[print(hashlib.sha256(open(f,'rb').read()).hexdigest()+'  '+f) for f in ['README.md','capsule_manifest.json','csl_ledger.jsonl','run_audit.py']]"
Compare the Python output lines with SHA256SUMS.txt. SHA256SUMS.txt does not hash itself.

## Files
run_audit.py (harness + fixtures + ledger generator), csl_ledger.jsonl (10 state records S0-S9), capsule_manifest.json, SHA256SUMS.txt.
