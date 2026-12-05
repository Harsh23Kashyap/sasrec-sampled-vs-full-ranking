"""Development-slice baseline: SASRec versus PopRec on validation items only. Refuses to overwrite its outputs."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import recsys as r  # noqa: E402
sys.path.insert(0, os.path.join(r.PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

OUT = os.path.join(r.PKG, "results", "baseline-dev")
DEV_USERS, DEV_SEED, TRAIN_SEED, EPOCHS, EVAL_AT = 3000, 0, 1, 20, (10, 20)


def dev_slice(train, valid):
    eligible = sorted(u for u in train if valid[u])
    rng = np.random.default_rng(DEV_SEED)
    return [int(u) for u in rng.choice(eligible, DEV_USERS, replace=False)]


def main():
    assert integrity.sha256_file(r.DATA) == r.DATA_SHA256
    os.makedirs(OUT, exist_ok=False)
    train, valid, test, usernum, itemnum = r.load_split()
    users = dev_slice(train, valid)
    pop = r.popularity(train, valid, itemnum, "valid")
    progress = os.path.join(OUT, "progress.jsonl")
    snapshots = {}

    def on_epoch(epoch, model):
        if epoch not in EVAL_AT:
            return None
        rows, _ = r.evaluate({"sasrec": r.sasrec_scorer(model), "poprec": r.poprec_scorer(pop)},
                             users, "valid", train, valid, test, itemnum, seed=DEV_SEED + 100)
        snapshots[epoch] = rows
        summ = r.summarise(rows, ["sasrec", "poprec"])
        r_ = {"epoch": epoch, **summ}
        integrity.append_progress(progress, r_)
        print(json.dumps(r_), flush=True)
        return summ

    _, history = r.train_sasrec(train, usernum, itemnum, EPOCHS, TRAIN_SEED, on_epoch)
    with integrity.open_new(os.path.join(OUT, "history.json"), "x") as f:
        json.dump(history, f, indent=1)
    best = max(EVAL_AT, key=lambda e: r.summarise(snapshots[e], ["sasrec"])["sasrec_sampled_ndcg10"])
    rows = snapshots[best]
    with integrity.open_new(os.path.join(OUT, "per_user.jsonl"), "x") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    diff = r.per_user_ndcg(rows, "sasrec", "sampled") - r.per_user_ndcg(rows, "poprec", "sampled")
    rng = np.random.default_rng(7)
    boots = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(2000)]
    rel = r.relative_gain_bootstrap(rows, "sasrec", "poprec", 2000, seed=8)
    summary = {"selected_epoch_by_validation": best, **r.summarise(rows, ["sasrec", "poprec"]),
               "sampled_ndcg_diff_mean": float(diff.mean()),
               "sampled_ndcg_diff_ci95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
               "relative_gain_check": rel}
    with integrity.open_new(os.path.join(OUT, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
