"""Check a case card exported from the bench against the published data.json and, when present, the per-user results file.

Usage: python3 website/tools/check_export.py <card.json> [data.json]
Exit 0 when every check passes, 1 otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)
MODELS = ("sasrec", "poprec", "transition")


def find_data(arg):
    for path in ([arg] if arg else []) + [os.path.join(SITE, "dist", "data.json"), os.path.join(SITE, "public", "data.json")]:
        if path and os.path.exists(path):
            return path
    raise SystemExit("FAIL no data.json found")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    card = json.load(open(sys.argv[1]))
    data_path = find_data(sys.argv[2] if len(sys.argv) > 2 else None)
    data = json.load(open(data_path))
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "user", "target", "comparison", "ranks", "top10"):
        if key not in card:
            problems.append(f"card lacks {key}")
    if problems:
        return report(problems)
    if card["kind"] != "case-card" or card["schema"] != 1:
        problems.append("not a schema 1 case card")
    if card["data_sha256"] != data["data_sha256"]:
        problems.append("card data_sha256 differs from data.json")
    if card["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not card["claim_ids"] or not set(card["claim_ids"]) <= known:
        problems.append("claim_ids empty or not in data.json")
    if card["comparison"] not in ("poprec", "transition"):
        problems.append("comparison model unknown")

    case = next((c for c in data["cases"] if c["user"] == card["user"]), None)
    if case is None:
        problems.append(f"user {card['user']} is not a saved case")
    else:
        if case["target"] != card["target"]:
            problems.append("target differs from data.json")
        for m in MODELS:
            if card["ranks"].get(m) != case["ranks"][m]:
                problems.append(f"{m} ranks differ from data.json")
            want = {"sampled": case["ranks"][m]["sampled"] < 10, "full": case["ranks"][m]["full"] < 10}
            if card["top10"].get(m) != want:
                problems.append(f"{m} top-10 flags are wrong")

    per_user = os.path.join(PKG, "results", "primary", "per_user.jsonl")
    if os.path.exists(per_user) and not problems:
        if hashlib.sha256(open(per_user, "rb").read()).hexdigest() != card.get("per_user_sha256"):
            problems.append("per_user.jsonl hash differs from the card")
        with open(per_user) as f:
            row = next((json.loads(l) for l in f if json.loads(l)["user"] == card["user"]), None)
        if row is None:
            problems.append("user not in per_user.jsonl")
        else:
            for m in MODELS:
                if (row[f"{m}_full_rank"], row[f"{m}_sampled_rank"]) != (card["ranks"][m]["full"], card["ranks"][m]["sampled"]):
                    problems.append(f"{m} ranks differ from per_user.jsonl")
        checked = "data.json and per_user.jsonl"
    else:
        checked = "data.json"
    return report(problems, checked)


def report(problems, checked="data.json"):
    for p in problems:
        print("FAIL", p)
    print("case card", "FAIL" if problems else f"PASS (checked against {checked})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
