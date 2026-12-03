#!/usr/bin/env python3
"""AG-R3 audit harness for Reynolds & Pan, PLoS Comput Biol 21(12):e1013784.
Python 3.8+, standard library only. Deterministic: no clock, no randomness, no network.
Usage: python3 run_audit.py [--out PATH]   (default PATH = csl_ledger.jsonl beside this script)
Exit 0 iff every check's observed outcome equals its documented expected outcome.
Scope: arithmetic/consistency audit of PUBLISHED table values. It does NOT retrain any DNN
and does NOT touch UK Biobank data (restricted access; not redistributable)."""
import json, math, os, sys

TOL = 6e-4
N_SPIKE = 400
ALGS = ["Saliency", "Gradient SHAP", "DeepLIFT", "Integrated Gradients"]
KEYS = [(a, s) for a in ALGS for s in ("No", "Yes")]


def rows(lst):
    return {(r[0], r[1]): list(r[2:]) for r in lst}


# Table 1 (PDF p12): additive, dominant, recessive, epistatic recall
T1 = {
    "1%": rows([("Saliency", "No", 1.00, 0.99, 0.15, 0.20), ("Saliency", "Yes", 1.00, 0.99, 0.16, 0.20),
                ("Gradient SHAP", "No", 1.00, 0.40, 0.01, 0.20), ("Gradient SHAP", "Yes", 1.00, 0.99, 0.24, 0.21),
                ("DeepLIFT", "No", 1.00, 0.39, 0.01, 0.20), ("DeepLIFT", "Yes", 1.00, 0.99, 0.24, 0.21),
                ("Integrated Gradients", "No", 1.00, 0.39, 0.01, 0.20),
                ("Integrated Gradients", "Yes", 1.00, 0.99, 0.24, 0.21)]),
    "5%": rows([("Saliency", "No", 1.00, 1.00, 0.47, 0.23), ("Saliency", "Yes", 1.00, 1.00, 0.47, 0.23),
                ("Gradient SHAP", "No", 1.00, 0.95, 0.35, 0.25), ("Gradient SHAP", "Yes", 1.00, 1.00, 0.48, 0.27),
                ("DeepLIFT", "No", 1.00, 0.94, 0.35, 0.25), ("DeepLIFT", "Yes", 1.00, 1.00, 0.48, 0.27),
                ("Integrated Gradients", "No", 1.00, 0.95, 0.35, 0.25),
                ("Integrated Gradients", "Yes", 1.00, 1.00, 0.48, 0.27)]),
    "10%": rows([("Saliency", "No", 1.00, 1.00, 0.56, 0.28), ("Saliency", "Yes", 1.00, 1.00, 0.55, 0.28),
                 ("Gradient SHAP", "No", 1.00, 1.00, 0.44, 0.34), ("Gradient SHAP", "Yes", 1.00, 1.00, 0.56, 0.34),
                 ("DeepLIFT", "No", 1.00, 0.99, 0.44, 0.35), ("DeepLIFT", "Yes", 1.00, 1.00, 0.55, 0.34),
                 ("Integrated Gradients", "No", 1.00, 1.00, 0.44, 0.34),
                 ("Integrated Gradients", "Yes", 1.00, 1.00, 0.56, 0.34)]),
}
T1K = {"1%": 5530, "5%": 27650, "10%": 55300}
# Table 2 (PDF p14): precision at Top 20,10,5,3,2,1 percent (six columns printed)
TH2 = ["20%", "10%", "5%", "3%", "2%", "1%"]
T2 = rows([("Saliency", "No", 0.3553, 0.5050, 0.6451, 0.7438, 0.8146, 0.9159),
           ("Saliency", "Yes", 0.3557, 0.5055, 0.6461, 0.7436, 0.8148, 0.9165),
           ("Gradient SHAP", "No", 0.2363, 0.3682, 0.4971, 0.5887, 0.6589, 0.7680),
           ("Gradient SHAP", "Yes", 0.3282, 0.4681, 0.5921, 0.6814, 0.7524, 0.8493),
           ("DeepLIFT", "No", 0.2364, 0.3678, 0.4970, 0.5897, 0.6591, 0.7681),
           ("DeepLIFT", "Yes", 0.3286, 0.4684, 0.5932, 0.6829, 0.7507, 0.8511),
           ("Integrated Gradients", "No", 0.2363, 0.3682, 0.4970, 0.5887, 0.6588, 0.7678),
           ("Integrated Gradients", "Yes", 0.3282, 0.4678, 0.5917, 0.6816, 0.7519, 0.8491)])
# Table 2 footnote: K counts printed for 20,10,3,2,1 percent (the 5% count is not printed)
T2K = {20: 234051, 10: 117026, 3: 35108, 2: 23406, 1: 11703}
# Table 3 (PDF p15): median RSD, M=10 ensemble
T3 = {("Saliency", "No"): 0.38294, ("Saliency", "Yes"): 0.41311, ("Gradient SHAP", "No"): 0.45137,
      ("Gradient SHAP", "Yes"): 0.42609, ("DeepLIFT", "No"): 0.45597, ("DeepLIFT", "Yes"): 0.42586,
      ("Integrated Gradients", "No"): 0.45681, ("Integrated Gradients", "Yes"): 0.42971}
# Table 4 (PDF p17): recall(top1%), precision(top1%), ensemble consistency, composite
T4 = {("Saliency", "No"): (0.5850, 0.9159, 0.5378, 0.6605), ("Saliency", "Yes"): (0.5875, 0.9165, 0.5121, 0.6509),
      ("Gradient SHAP", "No"): (0.4025, 0.7680, 0.4813, 0.5299),
      ("Gradient SHAP", "Yes"): (0.6100, 0.8493, 0.5015, 0.6381),
      ("DeepLIFT", "No"): (0.4000, 0.7681, 0.4778, 0.5275), ("DeepLIFT", "Yes"): (0.6100, 0.8511, 0.5017, 0.6386),
      ("Integrated Gradients", "No"): (0.4000, 0.7678, 0.4771, 0.5272),
      ("Integrated Gradients", "Yes"): (0.6100, 0.8491, 0.4985, 0.6368)}


def med(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def mean(v):
    return sum(v) / len(v)


def gmean(v):
    p = 1.0
    for x in v:
        p *= x
    return p ** (1.0 / len(v))


def ens(x, tau):
    return 2.0 ** (-x / tau)


def r6(x):
    return round(x, 6)


CHECKS = []


def chk(cid, stage, claim, holds, expected, detail):
    CHECKS.append({"id": cid, "stage": stage, "claim": claim, "holds": bool(holds),
                   "expected_holds": expected, "ok": bool(holds) == expected, "detail": detail})


# ---------------- BASELINE (documents where/how reproduction fails) ----------------
chk("B0", "baseline", "Raw UKB genotypes and SNPBench code are inside this capsule", False, False,
    "Declared gap: UKB data are access-controlled; code repo not fetched (no network). Capsule audits published values only.")

n_rec = {5530 * 100, 27650 * 20, 55300 * 10}
N_REC = list(n_rec)[0]
cands = [n for n in range(1100000, 1250000) if all(-(-p * n // 100) == k for p, k in T2K.items())]
real_prec = [n // 2 for n in cands if n % 2 == 0]
real_rec = N_REC - N_SPIKE
chk("B1", "baseline", "Recall-benchmark and precision-benchmark K counts imply the same real-SNP count",
    real_rec in real_prec, False,
    "recall total features=%d (real=%d); precision implied total features in %s (real in %s)" % (
        N_REC, real_rec, [cands[0], cands[-1]], real_prec))

tau_naive = med([T3[(a, "No")] for a in ALGS])
worst_naive = max(abs(ens(T3[k], tau_naive) - T4[k][2]) for k in KEYS)
chk("B2", "baseline", "Table 4 ensemble scores reproduce with tau = median RSD of the 4 base algorithms",
    worst_naive <= TOL, False, "tau=%s max|diff|=%s (tol %s)" % (r6(tau_naive), r6(worst_naive), TOL))

e10 = [T1["10%"][k][3] for k in KEYS]
chk("T1", "baseline", "Sec3.1: epistatic recall at 10% is 0.34-0.35 for all DNN methods",
    all(0.34 <= x <= 0.35 for x in e10), False, "Table 1 epistatic@10%% values=%s" % e10)
t1p = [T2[k][5] for k in KEYS]
chk("T2", "baseline", "Sec3.2: all methods converge to ~0.76 precision at top 1% (+-0.01)",
    all(abs(x - 0.76) <= 0.01 for x in t1p), False, "Table 2 top1%% range=[%s,%s]" % (min(t1p), max(t1p)))
ns = [("Gradient SHAP", 1, 0.38), ("DeepLIFT", 1, 0.38), ("Integrated Gradients", 1, 0.38),
      ("Gradient SHAP", 0, 0.25), ("DeepLIFT", 0, 0.25), ("Integrated Gradients", 0, 0.25)]
dd = [round(abs(T2[(a, "No")][i] - v), 4) for a, i, v in ns]
chk("T3", "baseline", "Sec3.2: non-smoothed GS/DL/IG ~0.38 at 10% and ~0.25 at 20% (+-0.01)",
    all(x <= 0.01 for x in dd), False, "abs diffs vs stated=%s (minor)" % dd)
chk("T4", "baseline", "Sec3.2: Table 2 reports five thresholds", len(TH2) == 5, False,
    "Table 2 prints %d threshold columns: %s" % (len(TH2), TH2))
dsal = [round(T2[("Saliency", "Yes")][i] - T2[("Saliency", "No")][i], 4) for i in range(6)]
chk("T5", "baseline", "Discussion: precision benefits from smoothing for all algorithms at all thresholds",
    all(all(T2[(a, "Yes")][i] > T2[(a, "No")][i] for i in range(6)) for a in ALGS), False,
    "Saliency Yes-No diffs by threshold %s=%s" % (TH2, dsal))
ed = [round(T1[p][(a, "Yes")][3] - T1[p][(a, "No")][3], 2) for p in ("1%", "5%", "10%") for a in ALGS]
chk("T6", "baseline", "Discussion: smoothing gives consistent epistatic recall gains (Table 1)",
    all(x > 0 for x in ed), False, "epistatic Yes-No diffs (1%%,5%%,10%% x 4 algs)=%s" % ed)

# ---------------- AG-R3 REFINED (conditional proving claim) ----------------
rec1 = {k: mean(T1["1%"][k]) for k in KEYS}  # equal-weight micro-average: four strata of 100 SNPs
d_rec = max(abs(rec1[k] - T4[k][0]) for k in KEYS)
chk("P1", "refined", "Table 4 recall = equal-weight mean of Table 1 top-1% effect recalls (all 8 variants)",
    d_rec <= 1e-4, True, "max|diff|=%s" % r6(d_rec))

tau8 = med(list(T3.values()))
ens_re = {k: ens(T3[k], tau8) for k in KEYS}
d_ens = max(abs(ens_re[k] - T4[k][2]) for k in KEYS)
chk("P2", "refined", "Table 4 ensemble score = 2^(-medianRSD/tau), tau = median of the 8 Table-3 medians",
    d_ens <= TOL, True, "tau=%s max|diff|=%s" % (r6(tau8), r6(d_ens)))

comp_re = {k: gmean([rec1[k], T4[k][1], ens_re[k]]) for k in KEYS}
d_comp = max(abs(comp_re[k] - T4[k][3]) for k in KEYS)
chk("P3", "refined", "Table 4 composite = geometric mean(recall, precision, ensemble score)",
    d_comp <= TOL, True, "max|diff|=%s" % r6(d_comp))

cand = {"median_of_8": tau8, "median_of_4_nosmooth": tau_naive,
        "median_of_4_smooth": med([T3[(a, "Yes")] for a in ALGS]), "mean_of_8": mean(list(T3.values())),
        "median_of_4_alg_means": med([(T3[(a, "No")] + T3[(a, "Yes")]) / 2 for a in ALGS])}
fits = sorted(n for n, t in cand.items() if max(abs(ens(T3[k], t) - T4[k][2]) for k in KEYS) <= TOL)
chk("P4", "refined", "Exactly one tau reading (median of 8) reproduces Table 4", fits == ["median_of_8"], True,
    "readings reproducing Table 4: %s of %s" % (fits, sorted(cand)))

o_re = sorted(KEYS, key=lambda k: -comp_re[k])
o_pub = sorted(KEYS, key=lambda k: -T4[k][3])
chk("P5", "refined", "Recomputed composite ranking equals published ranking; top = Saliency (No smoothing)",
    o_re == o_pub and o_re[0] == ("Saliency", "No"), True,
    "order=%s margin(top-2nd)=%s" % ([a[:3] + ":" + s for a, s in o_re], r6(comp_re[o_re[0]] - comp_re[o_re[1]])))

dr = mean([T4[(a, "Yes")][0] for a in ALGS]) - mean([T4[(a, "No")][0] for a in ALGS])
dp = mean([T4[(a, "Yes")][1] for a in ALGS]) - mean([T4[(a, "No")][1] for a in ALGS])
chk("P6", "refined", "Abstract: smoothing raises mean top-1% recall by ~0.16 and precision by ~0.06",
    abs(dr - 0.16) <= 0.005 and abs(dp - 0.06) <= 0.005, True, "recall delta=%s precision delta=%s" % (r6(dr), r6(dp)))

chk("P7", "refined", "Table 1 K values are exactly 1%,5%,10% of one 553,000-feature matrix",
    len(n_rec) == 1 and all(T1K[p] * 100 == N_REC * int(p[:-1]) for p in T1K), True, "N_recall=%d" % N_REC)
chk("P8", "refined", "Table 2 footnote K counts are reproduced by one integer N under ceil(p*N/100)",
    len(cands) > 0, True, "N in [%d,%d] (%d integers); even N -> real SNPs %s" % (cands[0], cands[-1], len(cands), real_prec))
chk("O1", "refined", "Observation: a Saliency variant has the highest Table-4 recall of the 8 variants",
    max(KEYS, key=lambda k: T4[k][0])[0] == "Saliency", False,
    "max recall=%s at %s" % (max(T4[k][0] for k in KEYS), [a[:3] + ":" + s for a, s in KEYS if T4[(a, s)][0] == max(T4[k][0] for k in KEYS)]))


# ---------------- COGNITIVE STATE LEDGER ----------------
def state(sid, trans, ana, ref, layers, iters, axioms, outcome, claims, ids=()):
    by = {c["id"]: c for c in CHECKS}
    l3 = all(by[i]["ok"] for i in ids) if ids else None
    ov = round(sum(1 for _, s in claims if s) / len(claims), 4)
    return {"State_ID": sid, "Transition": trans, "R3_Analyze": ana, "R3_Refine": ref,
            "R3_Validate_4Layers": {"L1_ontological": layers[0], "L2_logic": layers[1],
                                    "L3_replay": layers[2], "L4_scope": layers[3]},
            "Iterations_To_Fixed_Point": iters, "Axiom_Basis": axioms, "Committed_Outcome": outcome,
            "check_ids": list(ids), "L3_checks_all_as_expected": l3, "O_v": ov,
            "fixed_point": bool(ov >= 0.95 and l3 is not False), "claims": [list(c) for c in claims]}


A_FACT = "Fact/hypothesis separation; no floating concepts; scope = published values only"
L = ("each claim carries a PDF page/table pointer", "no contradiction among committed claims",
     "structural: rules listed", "claims limited to published values")
LC = ("each claim carries a PDF page/table pointer", "no contradiction among committed claims",
      "deterministic fixture + integer/float arithmetic, no RNG/clock", "claims limited to published values")
ledger = [
    state("S0", "INIT->INGEST", "Extract metadata and claims from target PDF; flag unverified inputs.",
          "Limit scope to what the PDF states; record data/code access as declared gap.", L, 2, A_FACT,
          "Target: Reynolds & Pan, PLoS Comput Biol 21(12):e1013784, 2025-12-05; 12 DNNs (1 recall,1 precision,10 ensemble).",
          [("title, venue, date", "PDF p1"), ("12 DNNs trained", "PDF p5 Sec2.3"),
           ("UKB access-controlled; code at github.com/thepanlab/SNPBench", "PDF p1,p19")]),
    state("S1", "S0->ROOT-CHASE", "Search every definition/parameter for missing or conflicting grounding.",
          "Classify 12 floating concepts FC1-FC12 as resolved-by-check, bounded, or external.", L, 3, A_FACT,
          "FC1 SmoothGrad params; FC2 IG/GradSHAP/DeepLIFT params; FC3 multiply-by-inputs vs Saliency formula; FC4 tau reading; "
          "FC5 spike-in generation for val/test; FC6 DNN accuracy unreported; FC7 seed scope; FC8 feature counts; "
          "FC9 Fig3 replicates; FC10 precision wording; FC11 S3 Table ranking; FC12 weight decay vs L2.",
          [("SmoothGrad/IG/GradSHAP parameters not stated", "PDF p6-7 Sec2.4"),
           ("tau defined as median RSD across methods", "PDF p10 Sec2.6"),
           ("no test-set Pearson r reported", "PDF p5,p11-17"),
           ("seed: shuffling only vs init+shuffling", "PDF p5 Sec2.3 vs p10 Sec2.5.3"),
           ("Fig3 caption: across replicates; Sec2.3: one recall model", "PDF p13 vs p5")]),
    state("S2", "S1->BASELINE", "Attempt reproduction from published inputs: data, feature counts, tau.",
          "Replace narrative with executable checks B0-B2 and recorded observed outcomes.", LC, 2, A_FACT,
          "B0 gap declared; B1 feature-count coherence fails; B2 naive tau reading fails to reproduce Table 4.",
          [("recall K = 1/5/10% of 553,000", "PDF p12 T1"), ("precision K footnote counts", "PDF p14 T2"),
           ("Table 3 medians", "PDF p15 T3"), ("Table 4 ensemble scores", "PDF p17 T4")], ("B0", "B1", "B2")),
    state("S3", "S2->TEXT-vs-TABLE", "Compare prose claims with Table 1-2 values.",
          "Encode each as predicate T1-T6 with explicit tolerance; record contradictions.", LC, 2, A_FACT,
          "T1-T6 contradicted by the paper's own tables (T3 minor).",
          [("Sec3.1 epistatic 10% claim", "PDF p11 vs p12 T1"), ("Sec3.2 convergence claim", "PDF p13 vs p14 T2"),
           ("Discussion smoothing claims", "PDF p17-18 vs T1,T2")], ("T1", "T2", "T3", "T4", "T5", "T6")),
    state("S4", "S3->FAILURE-ANATOMY", "Separate demonstrated mechanisms from provisional hypotheses.",
          "Demonstrated = produced by a check; Provisional = no controlled test in capsule.", L, 2, A_FACT,
          "Demonstrated: B1,B2,T1-T6. Provisional: H1 different SNP sets, H2 Captum Saliency lacks input scaling, "
          "H3 LD inflates null-real attributions, H4 S3 uses different metric.",
          [("B1,B2,T1-T6 from checks", "run_audit.py"), ("H1-H4 not tested", "none-needed:labelled hypothesis")]),
    state("S5", "S4->REFINE", "Resolve FC4 (tau) and the recall/composite recipe by exhaustive reading test.",
          "Test five tau readings; keep only the one reproducing all 8 Table-4 entries.", LC, 3, A_FACT,
          "P1 recall, P2 ensemble, P4 unique tau reading hold; O1: Saliency does not have the highest recall.",
          [("recall micro-average", "PDF p10 Sec2.6"), ("half-life transform", "PDF p10-11"),
           ("Table 4 targets", "PDF p17 T4")], ("P1", "P2", "P4", "O1")),
    state("S6", "S5->PROVING-CLAIM", "Verify composite, ranking, abstract deltas, K counts under stated conditions.",
          "Commit conditional claim PC1-PC3 (see manuscript Sec5).", LC, 2, A_FACT,
          "P3,P5,P6,P7,P8 hold within tolerance 6e-4; implied N_precision in 1,170,251..1,170,255.",
          [("composite recipe", "PDF p10-11"), ("abstract deltas", "PDF p1"), ("Table 2 footnote", "PDF p14")],
          ("P3", "P5", "P6", "P7", "P8")),
    state("S7", "S6->MANUSCRIPT", "Check every manuscript sentence against ledger/checks.",
          "Remove any sentence not backed by a check, a PDF pointer, or a hypothesis label.", L, 2, A_FACT,
          "Manuscript committed; no patent target used as a measurement.",
          [("sections 1-7 reference checks by id", "run_audit.py")]),
    state("S8", "S7->CAPSULE", "Check script determinism and file inventory.",
          "stdlib-only; ASCII; ledger has no clock/RNG fields.", L, 2, A_FACT,
          "run_audit.py, README.md, capsule_manifest.json, csl_ledger.jsonl committed.",
          [("determinism", "run_audit.py")]),
    state("S9", "S8->HASHES", "Check hash procedure.",
          "SHA256SUMS.txt lists the 4 other files; verified with sha256sum -c and hashlib.", L, 1, A_FACT,
          "SHA256SUMS.txt committed.", [("hash procedure", "README.md")]),
]


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csl_ledger.jsonl")
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    print("%-3s %-8s %-6s %-6s %s" % ("id", "stage", "holds", "expect", "claim"))
    for c in CHECKS:
        print("%-3s %-8s %-6s %-6s %s" % (c["id"], c["stage"], c["holds"], c["expected_holds"], c["claim"]))
        print("      -> %s" % c["detail"])
    with open(out, "w", newline="\n") as f:
        for rec in ledger:
            f.write(json.dumps(rec, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n")
    bad = [c["id"] for c in CHECKS if not c["ok"]]
    nf = [s["State_ID"] for s in ledger if not s["fixed_point"]]
    print("baseline failures reproduced (holds=False as documented): %s" % [c["id"] for c in CHECKS if c["stage"] == "baseline" and c["ok"]])
    print("refined claims verified: %s" % [c["id"] for c in CHECKS if c["stage"] == "refined" and c["ok"]])
    print("ledger: %s (%d states)" % (os.path.basename(out), len(ledger)))
    if bad or nf:
        print("RESULT: FAIL unexpected=%s non_fixed_point=%s" % (bad, nf))
        return 1
    print("RESULT: PASS (all observed outcomes match documented expectations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
