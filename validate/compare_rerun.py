"""Compare the clean rerun with the first primary run by the PROTOCOL.md rerun tolerance rule.

Rule (PROTOCOL.md, Rerun tolerance): G_full, G_sampled and D each within 0.05 of the first run and
the same verdict label. Per-user ranks and the other summary fields are compared too and reported,
but they do not decide the match. Reads output files only; imports no producer module.

Usage: python3 -B validate/compare_rerun.py <first_run_dir> <rerun_dir> <out_json>
"""
import hashlib
import json
import os
import sys

TOL = 0.05
PRIMARY_KEYS = ("full_rel_gain", "sampled_rel_gain", "difference")
MODELS = ("sasrec", "poprec", "transition")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with open(path) as f:
        return {r["user"]: r for r in map(json.loads, f)}


def compare(first, second):
    a = json.load(open(os.path.join(first, "summary.json")))
    b = json.load(open(os.path.join(second, "summary.json")))
    diffs, info = [], {}
    for k in PRIMARY_KEYS:
        d = abs(a["primary"][k] - b["primary"][k])
        info[f"primary.{k}"] = {"first": a["primary"][k], "rerun": b["primary"][k], "abs_diff": d}
        if d > TOL:
            diffs.append(f"primary.{k}: {a['primary'][k]:.4f} vs {b['primary'][k]:.4f} (diff {d:.4f} > {TOL})")
    info["verdict"] = {"first": a["verdict"], "rerun": b["verdict"]}
    if a["verdict"] != b["verdict"]:
        diffs.append(f"verdict: {a['verdict']} vs {b['verdict']}")

    ra, rb = rows(os.path.join(first, "per_user.jsonl")), rows(os.path.join(second, "per_user.jsonl"))
    same_users = set(ra) == set(rb)
    same_targets = same_users and all(ra[u]["target"] == rb[u]["target"] for u in ra)
    rank_equal = {}
    for m in MODELS:
        for p in ("full", "sampled"):
            key = f"{m}_{p}_rank"
            rank_equal[key] = sum(ra[u][key] == rb[u][key] for u in ra if u in rb)
    report = {
        "cohort_users_first": len(ra), "cohort_users_rerun": len(rb),
        "same_cohort": same_users, "same_targets": same_targets,
        "users_with_identical_rank": rank_equal,
        "selected_epoch": {"first": a["selected_epoch_by_validation"], "rerun": b["selected_epoch_by_validation"]},
        "full_hits": {"first": a["full_hits"], "rerun": b["full_hits"]},
        "secondary_transition_difference": {"first": a["secondary_transition"]["difference"],
                                            "rerun": b["secondary_transition"]["difference"]},
        "metrics_abs_diff": {k: abs(a[k] - b[k]) for k in a if k.endswith(("hit10", "ndcg10"))},
        "per_user_sha256": {"first": sha256(os.path.join(first, "per_user.jsonl")),
                            "rerun": sha256(os.path.join(second, "per_user.jsonl"))},
    }
    if not same_users:
        diffs.append("cohort membership differs")
    if not same_targets:
        diffs.append("test targets differ")
    return diffs, info, report


def self_test(first):
    """The rule must reject a rerun whose D moves by more than the tolerance or whose verdict flips."""
    import shutil
    import tempfile
    results = []
    for name, edit in (("D shifted by 0.06", lambda s: s["primary"].__setitem__("difference", s["primary"]["difference"] + 0.06)),
                       ("verdict flipped", lambda s: s.__setitem__("verdict", "inconclusive"))):
        tmp = tempfile.mkdtemp()
        shutil.copy(os.path.join(first, "per_user.jsonl"), tmp)
        s = json.load(open(os.path.join(first, "summary.json")))
        edit(s)
        json.dump(s, open(os.path.join(tmp, "summary.json"), "w"))
        results.append({"name": name, "rejected": bool(compare(first, tmp)[0])})
        shutil.rmtree(tmp)
    return results


def main(first, second, out):
    diffs, info, report = compare(first, second)
    rec = {"label": "clean rerun", "comparator": "validate/compare_rerun.py", "rule": "PROTOCOL.md Rerun tolerance",
           "compared": [f"primary.{k}" for k in PRIMARY_KEYS] + ["verdict"],
           "tolerances": {**{f"primary.{k}": TOL for k in PRIMARY_KEYS}, "verdict": "exact"},
           "matched": not diffs, "differences": diffs, "values": info, "informative": report,
           "comparator_self_test": self_test(first)}
    print(json.dumps(rec, indent=1))
    return rec


if __name__ == "__main__":
    main(*sys.argv[1:4])
