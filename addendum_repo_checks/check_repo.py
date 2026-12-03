#!/usr/bin/env python3
"""Addendum to the AG-R3 capsule: static checks of the SNPBench-main.zip archive against the paper.
Python 3.8+, stdlib only, deterministic, no network. It READS source text only; it executes no repo code,
trains nothing, and uses no UK Biobank data.
Usage: python3 check_repo.py [PATH_TO_SNPBench-main.zip] [--out PATH]
Exit 0 iff every observed outcome equals its documented expected outcome."""
import hashlib, json, os, re, sys, zipfile

ZIP_SHA256 = "4a890de5acc233c8d52a050bf615f9b9ad05e5aa2cb51563cf8df491e10ed959"
P = "SNPBench-main/"
here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
zpath = args[0] if args and not sys.argv[sys.argv.index(args[0]) - 1] == "--out" else os.path.join(here, "SNPBench-main.zip")
out = os.path.join(here, "csl_repo_ledger.jsonl")
if "--out" in sys.argv:
    out = sys.argv[sys.argv.index("--out") + 1]
    if zpath == out:
        zpath = os.path.join(here, "SNPBench-main.zip")

raw = open(zpath, "rb").read()
sha_ok = hashlib.sha256(raw).hexdigest() == ZIP_SHA256
z = zipfile.ZipFile(zpath)
names = set(z.namelist())


def txt(n):
    return z.read(P + n).decode("utf-8") if (P + n) in names else ""


attr, interp, train = txt("attribution.py"), txt("model/interpretation.py"), txt("train.py")
readme, spk = txt("README.md"), txt("spikein_config.yml")
data, dsets = txt("ukb_data.py"), txt("model/datasets.py")
CH = []


def chk(cid, claim, holds, expected, detail):
    CH.append({"id": cid, "claim": claim, "holds": bool(holds), "expected_holds": expected,
               "ok": bool(holds) == expected, "detail": detail})


chk("R0", "Archive bytes match the audited SHA-256", sha_ok, True, ZIP_SHA256 if sha_ok else "MISMATCH: other archive version")
chk("R1", "Repo is self-contained (imported 'utils' module is present)",
    (P + "utils.py") in names or not re.search(r"^import utils", attr + train, re.M), False,
    "attribution.py/train.py contain 'import utils' (set_logger, load_yaml, set_global_seed, RunningAverage); utils.py absent")
nt = re.search(r'nt_type="(\w+)", nt_samples=(\w+), stdevs=(\w+)', interp)
dflt = re.findall(r"nt_samples=(\d+),\s*nt_stdevs=([\d.]+)", interp)
chk("R2", "SmoothGrad = plain Captum 'smoothgrad' (mean of signed attributions)",
    bool(nt) and nt.group(1) == "smoothgrad", False,
    "NoiseTunnel nt_type=%s; wrapper defaults (nt_samples,nt_stdevs)=%s; attribution.py never overrides them: %s" % (
        nt.group(1) if nt else None, sorted(set(dflt)), "nt_samples" not in attr and "nt_stdevs" not in attr))
sal = re.search(r"'Saliency': \{(.*?)\},", attr, re.S).group(1)
gs = re.search(r"'GradShap': \{(.*?)\},", attr, re.S).group(1)
chk("R3", "Saliency is run with the same global (multiply_by_inputs) setting as the other algorithms",
    "mult_by_inputs" in sal, False, "Saliency params contain mult_by_inputs=%s; GradShap params contain it=%s" % (
        "mult_by_inputs" in sal, "mult_by_inputs" in gs))
lines = [l for l in train.splitlines() if "l2_lambda" in l]
other = [l for l in lines if "weight_decay=l2_lambda" not in l and "l2_lambda = float(cfg.get('l2_lambda'" not in l]
chk("R4", "Adam weight decay and L2 factor are two separate regularizers", len(other) > 0, False,
    "l2_lambda appears on %d lines: 1 definition + %d as optimizer weight_decay; other uses=%d; l1_lambda default 0.0" % (
        len(lines), len(lines) - len(other) - 1, len(other)))
dr = re.search(r"^dropout_rate:\s*([\d.]+)", readme, re.M)
chk("R5", "README example config matches paper (dropout 0.5; checkpoint metric Pearson r)",
    dr is not None and float(dr.group(1)) == 0.5 and "monitor_metric: \"pearson" in readme, False,
    "README dropout_rate=%s (paper 0.5); monitor_metric=%s (paper: Pearson); example config only, actual run configs not in archive" % (
        dr.group(1) if dr else None, re.search(r'monitor_metric:\s*"(\w+)"', readme).group(1)))
rho = {k: [float(x) for x in re.search(k + r"_rho_range:\s*\[([\d.]+),\s*([\d.]+)\]", spk).groups()]
       for k in ("add", "dom", "rec", "epi")}
lo, hi = min(v[0] for v in rho.values()), max(v[1] for v in rho.values())
chk("R6", "Spike-in target correlation is one common range [0.018,0.070] for all effect types",
    all(v == [lo, hi] for v in rho.values()), False,
    "per-type rho ranges=%s; union=[%s,%s] (equals paper's single range)" % (rho, lo, hi))
chk("R7", "GradientShap/DeepLIFT/IG receive a single mean-of-baselines vector",
    "bl = X_baseline.mean(dim=0, keepdim=True)" in attr and "'baselines': bl" in attr, True,
    "mode baseline snap_to_int=%s; bl=1 x n_features" % ("snap_to_int=True" in attr))
chk("R8", "IG uses n_steps=50, method=gausslegendre",
    "n_steps=50" in interp and 'method="gausslegendre"' in interp, True, "from model/interpretation.py defaults")
chk("R9", "Decoys: per-chunk permutation seeded decoy_seed+chunk_idx; val seed+1, test seed+2 (matches S1 Protocol)",
    "manual_seed(self.decoy_seed + int(chunk_idx))" in dsets and "val_decoy_seed = decoy_seed + 1" in train
    and "test_decoy_seed = decoy_seed + 2" in attr, True, "datasets.py, train.py, attribution.py")
chk("R10", "FC7 (does the ensemble seed also change weight initialization?) is resolvable from the archive",
    (P + "utils.py") in names, False, "train.py calls utils.set_global_seed(seed) but utils.py is absent; ensemble run configs absent")

state = {"State_ID": "S10", "Transition": "S9->REPO-INGEST",
         "R3_Analyze": "Compare floating concepts FC1-FC12 with source text of SNPBench-main.zip.",
         "R3_Refine": "Encode each as a static-text check R0-R10; no repo code executed.",
         "R3_Validate_4Layers": {"L1_ontological": "each claim names a repo file", "L2_logic": "no contradiction with S0-S9",
                                 "L3_replay": "regex over archive bytes pinned by SHA-256", "L4_scope": "static source text only"},
         "Iterations_To_Fixed_Point": 2, "Axiom_Basis": "Fact/hypothesis separation; scope = archive source text",
         "Committed_Outcome": "FC1,FC2,FC12 resolved; FC3 confirmed as deviation; FC7 stays open; README example differs from paper.",
         "checks": [{k: c[k] for k in ("id", "holds", "expected_holds", "ok")} for c in CH]}
with open(out, "w", newline="\n") as f:
    f.write(json.dumps(state, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n")
for c in CH:
    print("%-3s holds=%-5s expect=%-5s %s\n      -> %s" % (c["id"], c["holds"], c["expected_holds"], c["claim"], c["detail"]))
bad = [c["id"] for c in CH if not c["ok"]]
print("RESULT: %s" % ("PASS (all observed outcomes match documented expectations)" if not bad else "FAIL %s" % bad))
sys.exit(1 if bad else 0)
