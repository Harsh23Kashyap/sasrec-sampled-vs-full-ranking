"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")

    summary = json.load(open(os.path.join(PKG, "results", "primary", "summary.json")))
    p = summary["primary"]
    expect = {"full": 0, "sampled": 1, "difference": 2}
    keys = {"full": "full_rel_gain", "sampled": "sampled_rel_gain", "difference": "difference"}
    for name, i in expect.items():
        got = data["chart"][name]
        if (got["value"], got["low"], got["high"]) != (p[keys[name]], p["ci95_low"][i], p["ci95_high"][i]):
            problems.append(f"chart {name} differs from summary.json")
    if data["chart"]["margin"] != summary["margin"] or data["chart"]["verdict"] != summary["verdict"]:
        problems.append("chart margin or verdict differs from summary.json")

    per_user_path = os.path.join(PKG, "results", "primary", "per_user.jsonl")
    if hashlib.sha256(open(per_user_path, "rb").read()).hexdigest() != data["per_user_sha256"]:
        problems.append("per_user.jsonl hash differs")
    rows = {}
    with open(per_user_path) as f:
        for line in f:
            r = json.loads(line)
            rows[r["user"]] = r
    for case in data["cases"]:
        r = rows.get(case["user"])
        if r is None or r["target"] != case["target"]:
            problems.append(f"case user {case['user']} not found or target differs")
            continue
        for m, v in case["ranks"].items():
            if (v["full"], v["sampled"]) != (r[f"{m}_full_rank"], r[f"{m}_sampled_rank"]):
                problems.append(f"case user {case['user']} {m} ranks differ")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")

    for msg in problems:
        print("FAIL", msg)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['cases'])} cases, chart)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
