"""Independent validator for results/primary.

Written from PROTOCOL.md, the raw outputs and the paper's metric definitions only;
it imports nothing from src/ or scripts/. Recomputes Hit@10, NDCG@10, the relative
gains, D, the full-hit counts, the verdict and a paired bootstrap interval from
per_user.jsonl, checks the split, cohort and hashes against Video.txt, and runs
planted corruptions that the checks must reject.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private/code/SASRec.pytorch/python/data/Video.txt")
DATA_SHA = "b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651"
PRIMARY = os.path.join(PKG, "results/primary")
MODELS = ("sasrec", "poprec", "transition")
TOL = 1e-9
MARGIN = 0.20
COHORT = 27000
N_NEG = 100


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_data():
    seqs = {}
    with open(DATA) as f:
        for line in f:
            u, i = line.split()
            seqs.setdefault(int(u), []).append(int(i))
    return seqs


def hit(rank):
    return 1.0 if rank < 10 else 0.0


def ndcg(rank):
    return 1.0 / math.log2(rank + 2) if rank < 10 else 0.0


def gain(a, b):
    return a / b - 1.0


def endpoint(rows, model="sasrec", ref="poprec"):
    n = len(rows)
    m = lambda key: sum(ndcg(r[key]) for r in rows) / n
    g_full = gain(m(f"{model}_full_rank"), m(f"{ref}_full_rank"))
    g_samp = gain(m(f"{model}_sampled_rank"), m(f"{ref}_sampled_rank"))
    return g_full, g_samp, g_full - g_samp


def verdict(lo, hi, hits_a, hits_b):
    if min(hits_a, hits_b) < 200:
        return "inconclusive"
    if lo > MARGIN:
        return "supported"
    if hi < -MARGIN:
        return "reversed"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def bootstrap(rows, reps=2000, seed=2024):
    # own RNG and seed: the interval is compared by tolerance, not bit for bit
    import numpy as np
    rng = np.random.default_rng(seed)
    n = len(rows)
    c = {k: np.array([ndcg(r[k]) for r in rows]) for k in ("sasrec_full_rank", "poprec_full_rank", "sasrec_sampled_rank", "poprec_sampled_rank")}
    ds = np.empty(reps)
    for b in range(reps):
        idx = rng.integers(0, n, n)
        s = {k: v[idx].sum() for k, v in c.items()}
        ds[b] = gain(s["sasrec_full_rank"], s["poprec_full_rank"]) - gain(s["sasrec_sampled_rank"], s["poprec_sampled_rank"])
    return float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))


def run_checks(rows, summary, seqs, receipt, do_bootstrap=True):
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})
    n_items = max(i for s in seqs.values() for i in s)

    # identities, membership, split
    users = [r["user"] for r in rows]
    add("row order ascending by user", users == sorted(users))
    add("cohort users distinct", len(set(users)) == len(users), f"{len(set(users))} of {len(users)}")
    add("cohort size 27,000", len(rows) == COHORT == summary["cohort_size"] == summary["n_users"], str(len(rows)))
    eligible = {u for u, s in seqs.items() if len(s) >= 4}
    add("users with a test item = 30,629", len(eligible) == 30629, str(len(eligible)))
    add("cohort drawn from users with a test item", set(users) <= eligible)
    bad_target = [r["user"] for r in rows if r["user"] in seqs and seqs[r["user"]][-1] != r["target"]]
    add("target is each user's last action (test split)", not bad_target, f"{len(bad_target)} mismatches")

    # rank ranges: sampled rank against 100 negatives, full rank against unrated items
    bad_s = sum(1 for r in rows for m in MODELS if not 0 <= r[f"{m}_sampled_rank"] <= N_NEG)
    add("sampled ranks in [0, 100]", bad_s == 0, f"{bad_s} out of range")
    bad_f = 0
    for r in rows:
        cand = n_items - len(set(seqs.get(r["user"], [])[:-1]))
        bad_f += sum(1 for m in MODELS if not 0 <= r[f"{m}_full_rank"] <= cand)
    add("full ranks within the candidate count", bad_f == 0, f"{bad_f} out of range")
    half = sum(1 for r in rows for m in MODELS for p in ("full", "sampled") if (r[f"{m}_{p}_rank"] * 2) % 1)
    add("ranks are whole or half (ties count as half)", half == 0)

    # recompute every reported count and metric
    n = len(rows)
    for m in MODELS:
        for p in ("full", "sampled"):
            h = sum(hit(r[f"{m}_{p}_rank"]) for r in rows) / n
            g = sum(ndcg(r[f"{m}_{p}_rank"]) for r in rows) / n
            add(f"{m} {p} Hit@10", abs(h - summary[f"{m}_{p}_hit10"]) < TOL, f"{h:.6f}")
            add(f"{m} {p} NDCG@10", abs(g - summary[f"{m}_{p}_ndcg10"]) < TOL, f"{g:.6f}")
        fh = sum(1 for r in rows if r[f"{m}_full_rank"] < 10)
        add(f"{m} full-hit users", fh == summary["full_hits"][m], str(fh))

    g_full, g_samp, d = endpoint(rows)
    p = summary["primary"]
    add("G_full", abs(g_full - p["full_rel_gain"]) < TOL, f"{g_full:.6f}")
    add("G_sampled", abs(g_samp - p["sampled_rel_gain"]) < TOL, f"{g_samp:.6f}")
    add("D (primary endpoint)", abs(d - p["difference"]) < TOL, f"{d:.6f}")
    t_full, t_samp, t_d = endpoint(rows, "sasrec", "transition")
    st = summary["secondary_transition"]
    add("D against transition model", abs(t_d - st["difference"]) < TOL and abs(t_full - st["full_rel_gain"]) < TOL, f"{t_d:.6f}")
    lo_rep, hi_rep = p["ci95_low"][2], p["ci95_high"][2]
    add("reported interval contains D", lo_rep <= p["difference"] <= hi_rep)
    hits = summary["full_hits"]
    v = verdict(lo_rep, hi_rep, hits["sasrec"], hits["poprec"])
    add("verdict follows the protocol rule", v == summary["verdict"], v)
    add("ordering: SASRec sampled NDCG@10 above PopRec", summary["sasrec_sampled_ndcg10"] > summary["poprec_sampled_ndcg10"])
    recomputed = {"primary_endpoint": d, "G_full": g_full, "G_sampled": g_samp, "D_vs_transition": t_d, "verdict": v}

    if do_bootstrap:
        blo, bhi = bootstrap(rows)
        ok = abs(blo - lo_rep) < 0.03 and abs(bhi - hi_rep) < 0.03
        add("independent bootstrap interval for D within 0.03 of reported", ok, f"{blo:.4f} to {bhi:.4f}")
        add("independent verdict", verdict(blo, bhi, hits["sasrec"], hits["poprec"]) == summary["verdict"])
        recomputed["D_ci95_independent"] = [blo, bhi]

    # mechanism check, target side only (sampled negatives were not saved)
    pop = Counter(i for u, s in seqs.items() for i in (s[:-1] if len(s) >= 4 else s))
    order = sorted(range(1, n_items + 1), key=lambda i: -pop.get(i, 0))
    top = set(order[: int(n_items * 0.10)])
    share = sum(1 for r in rows if r["target"] in top) / n
    add("targets in top 10% popular within 0.01", abs(share - summary["mechanism_check"]["targets_in_top"]) < 0.01, f"{share:.4f}")
    recomputed["targets_in_top"] = share

    # hashes and receipt
    add("Video.txt sha256 matches PROTOCOL.md", sha256(DATA) == DATA_SHA)
    add("receipt input hash matches", DATA_SHA in receipt.get("input_sha256", {}).values())
    add("receipt exit 0 and not timed out", receipt.get("returncode") == 0 and not receipt.get("timed_out"))
    rs = json.loads(receipt["stdout"])
    same = all(rs[k] == summary[k] for k in rs)
    add("receipt stdout equals summary.json", same)
    return checks, recomputed


def main():
    rows = [json.loads(l) for l in open(os.path.join(PRIMARY, "per_user.jsonl"))]
    summary = json.load(open(os.path.join(PRIMARY, "summary.json")))
    with gzip.open(os.path.join(PKG, "results/receipts/primary.json.gz"), "rt") as f:
        receipt = json.load(f)
    seqs = load_data()
    checks, recomputed = run_checks(rows, summary, seqs, receipt)
    passed = all(c["ok"] for c in checks)

    def rejected(bad_rows, bad_summary=summary):
        c, _ = run_checks(bad_rows, bad_summary, seqs, receipt, do_bootstrap=False)
        return not all(x["ok"] for x in c)

    rng = random.Random(7)
    corrupt = []
    r1 = rows[:]
    i, j = 10, 20000
    r1[i], r1[j] = r1[j], r1[i]
    corrupt.append({"name": "reorder: swap two per-user rows", "rejected": rejected(r1)})
    r2 = copy.deepcopy(rows)
    k = next(x for x in range(len(r2)) if r2[x]["sasrec_full_rank"] >= 10)
    r2[k]["sasrec_full_rank"] = 0.0
    corrupt.append({"name": "score change: one SASRec full rank set to 0", "rejected": rejected(r2)})
    r3 = copy.deepcopy(rows)
    inside = {r["user"] for r in rows}
    outsider = next(u for u, s in sorted(seqs.items()) if len(s) >= 4 and u not in inside)
    r3[5] = {**r3[5], "user": outsider}
    r3.sort(key=lambda r: r["user"])
    corrupt.append({"name": "membership change: replace one cohort user with an outside user", "rejected": rejected(r3)})
    r4 = copy.deepcopy(rows)
    m = rng.randrange(len(r4))
    r4[m]["target"] = r4[m]["target"] % 23715 + 1
    corrupt.append({"name": "label flip: change one test target item", "rejected": rejected(r4)})
    s5 = copy.deepcopy(summary)
    s5["verdict"] = "tie"
    corrupt.append({"name": "verdict flip in summary.json", "rejected": rejected(rows, s5)})

    out = {
        "validator": "validate/validate_primary.py",
        "inputs": {
            "results/primary/per_user.jsonl": sha256(os.path.join(PRIMARY, "per_user.jsonl")),
            "results/primary/summary.json": sha256(os.path.join(PRIMARY, "summary.json")),
            "results/receipts/primary.json.gz": sha256(os.path.join(PKG, "results/receipts/primary.json.gz")),
            "Video.txt": DATA_SHA,
        },
        "passed": passed and all(c["rejected"] for c in corrupt),
        "checks": checks,
        "corruption_tests": corrupt,
        "recomputed": recomputed,
        "not_checked": [
            "exact cohort draw with seed 11 (the producer's RNG call sequence is not in PROTOCOL.md)",
            "negatives_in_top share (the sampled negatives were not saved)",
            "the bootstrap interval bit for bit (own RNG; compared within 0.03)",
        ],
    }
    path = os.path.join(PKG, "results/primary-validation.json")
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed": [c for c in checks if not c["ok"]], "corruption": corrupt, "recomputed": recomputed}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
