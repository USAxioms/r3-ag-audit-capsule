# AG-R3 reproducibility capsule: audit of Reynolds & Pan, PLoS Comput Biol 21(12):e1013784

Audit author: Michael Aaron Russell (ORCID 0009-0001-3360-6709, MICHAEL@USAXIOMS.COM).

Audit Deep Learning is an AG-R3 reproducibility and verification capsule documenting an executable audit of the published research of Reynolds and Pan:

Reynolds & Pan (2025). Benchmarking interpretability of deep learning for predictive genomics: Recall, precision, and variability of feature attribution. PLOS Computational Biology, 21(12), e1013784.

DOI: "10.1371/journal.pcbi.1013784" (https://doi.org/10.1371/journal.pcbi.1013784)

The capsule implements a structured audit workflow using executable verification procedures, Cognitive State Ledger (CSL) records, SHA-256 cryptographic integrity manifests, and supplementary static-source repository validation.

Its purpose is to make the examination of published numerical claims, internal consistency, computational assumptions, and available source-code evidence reproducible and independently inspectable.

The architecture consists of two complementary verification components:

1. Primary AG-R3 Audit: An executable arithmetic and internal-consistency examination of published Tables 1–4 and associated textual claims.
2. Repository Validation Addendum: An independent static-source examination of the supplied "SNPBench-main.zip" archive, extending the original audit with eleven additional repository-level checks.

Both components maintain structured CSL evidence records and independently identifiable verification procedures.

---

1. AUDIT OBJECTIVES

The capsule is designed to support the following objectives:

- Reproducibility: Preserve executable audit procedures, source fixtures, evidence ledgers, and integrity references.
- Numerical Verification: Recompute published recall, ensemble-consistency, and composite values from transcribed table data.
- Internal Consistency: Examine relationships between numerical tables, published feature counts, and associated textual claims.
- Epistemic Provenance: Maintain structured CSL records identifying audit states, transitions, evidence, and verification outcomes.
- Repository Examination: Extend the numerical audit through static inspection of the supplied research-source archive.
- Cryptographic Integrity: Maintain SHA-256 references for the capsule's principal artifacts and verification components.
- Independent Examination: Allow external examiners to execute the verification procedures using Python and the supplied files without network access.

The audit distinguishes demonstrated numerical discrepancies, reproduced failures, verified calculations, and unresolved hypotheses. These categories are not interchangeable.

---

2. REPOSITORY ARCHITECTURE

r3-ag-audit-capsule-main/
│
├── README.md
├── SHA256SUMS_ALL.txt
├── LICENSE
├── .gitignore
│
├── v1_capsule/
│   ├── README.md
│   ├── run_audit.py
│   ├── csl_ledger.jsonl
│   ├── capsule_manifest.json
│   └── SHA256SUMS.txt
│
└── addendum_repo_checks/
    ├── ADDENDUM_README.md
    ├── check_repo.py
    ├── csl_repo_ledger.jsonl
    ├── SNPBench-main.zip
    └── SHA256SUMS_ADDENDUM.txt

2.1 Root-Level Files

Artifact| Function
"README.md"| Primary capsule documentation and execution guide
"README_INDEX.md"| Capsule index, research identification, and verification overview
"SHA256SUMS_ALL.txt"| Aggregate SHA-256 checksum manifest
"LICENSE"| Repository-level Apache License 2.0
".gitignore"| Repository exclusion and development-artifact configuration

2.2 Primary AG-R3 Audit — "v1_capsule/"

This component contains the principal numerical and internal-consistency audit.

Artifact| Function
"run_audit.py"| Executable primary audit containing 18 verification checks
"csl_ledger.jsonl"| Ten structured CSL state records, S0–S9
"capsule_manifest.json"| Machine-readable audit identity, methodology, scope, and findings
"SHA256SUMS.txt"| Component-level SHA-256 integrity manifest
"README.md"| Primary audit documentation and execution instructions

The primary audit examines the numerical relationships and textual claims associated with the published research.

Its verification checks include baseline discrepancies, textual-versus-table comparisons, numerical refinement, and conditional verification of the published calculations.

2.3 Repository Validation Addendum — "addendum_repo_checks/"

The addendum extends the original audit through static examination of the included research-source archive.

Artifact| Function
"check_repo.py"| Executable repository validation containing 11 checks, R0–R10
"csl_repo_ledger.jsonl"| Additional CSL state S10
"SNPBench-main.zip"| Supplied source-code repository archive
"SHA256SUMS_ADDENDUM.txt"| Addendum-specific SHA-256 integrity manifest
"ADDENDUM_README.md"| Addendum methodology, scope, and execution documentation

The archive is examined as source text. The validation script does not execute the repository's code, retrain models, or access UK Biobank data.

The addendum preserves the original primary capsule while introducing additional source-level findings and evidence.

---

3. PRIMARY AUDIT METHODOLOGY

The primary audit examines the published research through executable numerical and logical checks.

Its 18 checks are organized into four categories.

3.1 Baseline Discrepancy Checks — B0–B2

These checks examine whether the published research inputs and numerical interpretations support the relevant claims.

They address:

- Availability of the underlying data and source code.
- Consistency between recall-benchmark and precision-benchmark feature counts.
- Whether the initially tested interpretation of the ensemble parameter reproduces the published Table 4 values.

The baseline checks distinguish reproduced discrepancies from claims that withstand subsequent refinement.

3.2 Textual Consistency Checks — T1–T6

These checks examine six textual claims against the paper's own published tables.

They test whether the narrative descriptions of recall, precision, smoothing, and threshold behavior agree with the reported numerical values.

A failed underlying claim can constitute a successful audit outcome when the executable check reproduces the documented contradiction.

3.3 Refined Numerical Verification — P1–P8

These checks examine refined numerical interpretations and their agreement with the published results.

They include:

- Recall reconstruction.
- Ensemble-score reconstruction.
- Composite-score reconstruction.
- Identification of the tested tau interpretation that reproduces Table 4.
- Published ranking reconstruction.
- Abstract-level smoothing differences.
- Recall feature-count consistency.
- Precision feature-count reconstruction.

The refined calculations are conditional on the transcribed published values and the assumptions documented in the audit.

3.4 Observational Check — O1

O1 examines the observation concerning which attribution variants achieve the highest Table 4 recall.

It is retained as a separately identified observation rather than conflated with the numerical proving claims.

---

4. REPOSITORY VALIDATION METHODOLOGY

The addendum introduces eleven additional checks, R0–R10.

These examine the supplied "SNPBench-main.zip" archive against the research claims and implementation details under consideration.

The checks address:

- Archive identity through a pinned SHA-256 digest.
- Repository completeness and missing imported utilities.
- NoiseTunnel configuration.
- Saliency and attribution configuration.
- Regularization implementation.
- Example configuration discrepancies.
- Spike-in correlation ranges.
- Baseline construction.
- Integrated Gradients configuration.
- Decoy-generation seed behavior.
- Unresolved ensemble initialization behavior.

The addendum distinguishes verified source-level matches from reproduced discrepancies and unresolved questions.

Important: Static source examination does not establish what occurred during the authors' actual experimental runs when the corresponding run configurations or implementation files are unavailable.

---

5. EXECUTION REQUIREMENTS

The capsule requires:

- Python 3.8 or later.
- Python standard library only.
- No network connection.
- No GPU.
- No UK Biobank data.
- No external data downloads.

The primary audit is designed to execute in under two seconds.

The repository addendum examines the supplied archive without executing its contents.

---

6. VERIFICATION PROCEDURE

Execute the following procedures from the repository root.

STEP 1 — Execute the Primary AG-R3 Audit

cd v1_capsule
python3 run_audit.py

The script:

1. Executes the 18 primary verification checks.
2. Prints the observed and expected outcomes.
3. Generates or regenerates "csl_ledger.jsonl".
4. Reports reproduced baseline discrepancies.
5. Reports refined verification outcomes.
6. Returns an exit status indicating whether observed outcomes match documented expectations.

Expected terminal conclusion:

RESULT: PASS (all observed outcomes match documented expectations)

An exit status of zero means the observed outcomes agree with the documented expectations. It does not mean that every underlying research assertion passed examination.

STEP 2 — Verify Primary Component Integrity

Remain inside "v1_capsule/" and execute:

sha256sum -c SHA256SUMS.txt

The manifest covers:

- "README.md"
- "capsule_manifest.json"
- "csl_ledger.jsonl"
- "run_audit.py"

The regenerated CSL ledger should remain byte-identical to the committed version for the supplied execution.

STEP 3 — Execute Repository Validation

Return to the repository root:

cd ..

Navigate to the addendum:

cd addendum_repo_checks

Execute:

python3 check_repo.py SNPBench-main.zip

The script:

1. Verifies the archive against its pinned SHA-256 digest.
2. Examines the specified repository source files.
3. Executes eleven static-source checks.
4. Generates or regenerates "csl_repo_ledger.jsonl".
5. Reports observed and expected outcomes.
6. Returns an exit status indicating whether all observed outcomes match their documented expectations.

Expected terminal conclusion:

RESULT: PASS (all observed outcomes match documented expectations)

A PASS indicates agreement with the expected audit outcomes, including checks designed to reproduce documented discrepancies.

STEP 4 — Verify Addendum Integrity

Remain inside "addendum_repo_checks/" and execute:

sha256sum -c SHA256SUMS_ADDENDUM.txt

This checks the integrity of the addendum's documented files.

STEP 5 — Verify Aggregate Capsule Integrity

Return to the repository root:

cd ..

Execute:

sha256sum -c SHA256SUMS_ALL.txt

Manifest maintenance notice: The supplied archive's aggregate manifest still references four manuscript files that are no longer included in this manuscript-free distribution. Consequently, this final aggregate verification currently reports those four files as missing. The aggregate manifest must be regenerated before the package-wide verification can be considered complete.

---

7. CSL EVIDENCE ARCHITECTURE

The capsule maintains two connected evidence components.

Primary CSL Ledger — S0–S9

The primary ledger preserves ten structured states documenting the audit's progression through:

- Initial research examination.
- Baseline discrepancy identification.
- Textual-versus-table comparison.
- Failure classification.
- Numerical refinement.
- Conditional verification.
- Capsule construction.
- Integrity verification.

Repository Addendum Ledger — S10

The additional state records the transition from the primary audit into repository-level source examination.

It documents the static-source checks, their evidence relationships, and the resulting findings.

Together, the ledgers provide structured records of the audit's development and the evidence supporting its documented outcomes.

The ledgers should be interpreted according to their actual contents and verification rules, rather than as independent proof of every underlying research assertion.

---

8. CRYPTOGRAPHIC INTEGRITY

The capsule employs SHA-256 integrity references at three levels:

1. Aggregate: "SHA256SUMS_ALL.txt"
2. Primary Audit: "v1_capsule/SHA256SUMS.txt"
3. Repository Addendum: "addendum_repo_checks/SHA256SUMS_ADDENDUM.txt"

The repository archive also has an independently pinned SHA-256 digest within "check_repo.py".

This organization provides multiple points at which an examiner can compare the supplied artifacts against their recorded cryptographic references.

A checksum match establishes byte-level agreement with the referenced digest. It does not independently establish authorship, trusted provenance, or scientific validity.

---

9. SCOPE AND LIMITATIONS

The capsule examines published numerical results, internal consistency, textual claims, and selected source-code implementation details.

It does not:

- Retrain the authors' deep-learning models.
- Execute the authors' complete experimental pipeline.
- Access UK Biobank data.
- Reproduce experiments using the original restricted research dataset.
- Establish what occurred in experimental runs when the corresponding configurations are unavailable.
- Resolve questions for which the required source files or experimental evidence are absent.

UK Biobank data are access-controlled and are not included or used in this capsule.

Accordingly, the audit makes no claim that the authors' original experiments have been independently replicated on UK Biobank data.

Its findings are limited to the published information and supplied source artifacts actually examined.

---

10. INDEPENDENT EXAMINATION

An independent examiner can:

1. Inspect the complete repository structure.
2. Review the capsule manifest and CSL evidence records.
3. Execute the primary numerical audit.
4. Execute the repository-validation addendum.
5. Examine the observed and expected outcomes.
6. Verify component-level cryptographic integrity.
7. Review unresolved questions and limitations.
8. Independently assess the relationship between the published claims and the reproduced evidence.

The executable procedures are designed to make the documented audit outcomes independently inspectable without requiring access to the original restricted dataset or external services.

---

11. GOVERNING VERIFICATION PRINCIPLE

The governing principle of AG-R3 is that assertions, evidence, assumptions, observed outcomes, and verification procedures must remain distinguishable and traceable.

A reproducibility capsule should not rely exclusively on the authority of its author or the conclusions of the research being examined.

It should provide the means to inspect the evidence, execute the procedures, reproduce the documented outcomes, and identify unresolved questions.

The primary audit and repository addendum implement this principle through structured CSL records, executable checks, and cryptographic integrity references.

BEGIN WITH PURPOSE. END IN TRUTH.

---

Repository: Audit Deep Learning / AG-R3

Research Target: Reynolds & Pan (2025), PLOS Computational Biology

Verification Architecture: AG-R3 | R³ | CSL Evidence Ledgers | SHA-256 Integrity | Numerical Verification | Static Repository Validation

Primary Audit: 18 checks

Repository Addendum: 11 checks

Total: 29 documented verification checks

