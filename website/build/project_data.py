"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
MODELS = ("sasrec", "poprec", "transition")
# Saved cases: the first three users in file order in each of four groups, so the bench shows every pattern the study found.
GROUPS = {
    "sampled-only": "SASRec in the top 10 among 100 sampled items, outside it in the full catalogue",
    "both": "SASRec in the top 10 under both rankings",
    "transition-ahead": "The transition control in the full top 10 and ahead of SASRec there",
    "neither": "SASRec outside the top 10 under both rankings",
}
PER_GROUP = 3


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def group_of(row):
    s_full, s_samp, t_full = row["sasrec_full_rank"], row["sasrec_sampled_rank"], row["transition_full_rank"]
    if t_full < 10 and t_full < s_full:
        return "transition-ahead"
    if s_full < 10:
        return "both"
    if s_samp < 10:
        return "sampled-only"
    return "neither"


def pick_cases(per_user_path):
    picked = {g: [] for g in GROUPS}
    with open(per_user_path) as f:
        for line in f:
            row = json.loads(line)
            g = group_of(row)
            if len(picked[g]) < PER_GROUP:
                picked[g].append({"user": row["user"], "target": row["target"], "group": g,
                                  "ranks": {m: {"full": row[f"{m}_full_rank"], "sampled": row[f"{m}_sampled_rank"]} for m in MODELS}})
            if all(len(v) == PER_GROUP for v in picked.values()):
                break
    return [c for g in GROUPS for c in picked[g]]


def catalogue_items(path):
    top = 0
    with open(path) as f:
        for line in f:
            top = max(top, int(line.split()[1]))
    return top


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if rel == "Video.txt":
                path = os.path.join(PKG, "private", "code", "SASRec.pytorch", "python", "data", "Video.txt")
            assert sha256(path) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, "results", "primary", "summary.json")))
    p = summary["primary"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "chart": {
            "full": {"value": p["full_rel_gain"], "low": p["ci95_low"][0], "high": p["ci95_high"][0]},
            "sampled": {"value": p["sampled_rel_gain"], "low": p["ci95_low"][1], "high": p["ci95_high"][1]},
            "difference": {"value": p["difference"], "low": p["ci95_low"][2], "high": p["ci95_high"][2]},
            "margin": summary["margin"],
            "verdict": summary["verdict"],
        },
        "catalogue_items": catalogue_items(os.path.join(PKG, "private", "code", "SASRec.pytorch", "python", "data", "Video.txt")),
        "sampled_negatives": 100,
        "groups": GROUPS,
        "cases": pick_cases(os.path.join(PKG, "results", "primary", "per_user.jsonl")),
        "per_user_sha256": sha256(os.path.join(PKG, "results", "primary", "per_user.jsonl")),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
