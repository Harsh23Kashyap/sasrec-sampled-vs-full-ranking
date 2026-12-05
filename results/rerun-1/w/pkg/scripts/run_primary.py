"""Sealed primary run: sampled versus full-ranking relative gain on the test cohort.

Run with no arguments. It checks the seal, then re-runs itself under prt.integrity.run_with_receipt
so the whole run leaves one gzip receipt. It refuses to start if results/primary exists.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import recsys as r  # noqa: E402
sys.path.insert(0, os.path.join(r.PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
from baseline_dev import dev_slice  # noqa: E402

OUT = os.path.join(r.PKG, "results", "primary")
COHORT_SIZE = 27000
COHORT_SEED, TRAIN_SEED, NEG_SEED, BOOT_SEED, N_BOOT = 11, 1, 12, 13, 2000
EPOCHS, EVAL_AT = 40, (10, 20, 30, 40)
MARGIN = 0.20


def preflight(pkg=r.PKG, out=OUT):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        return ["no seal at results/freeze.json"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(out):
        problems.append(f"{out} exists; results are never overwritten")
    return problems


def cohort(train, test, size):
    eligible = sorted(u for u in train if test[u])
    rng = np.random.default_rng(COHORT_SEED)
    if size is None or size >= len(eligible):
        return [int(u) for u in eligible]
    return sorted(int(u) for u in rng.choice(eligible, size, replace=False))


def mechanism_share(rows, negs, pop, top_frac=0.10):
    order = np.argsort(-pop[1:]) + 1
    top = set(order[: int(len(order) * top_frac)].tolist())
    neg_share = float(np.mean([np.mean([n in top for n in negs[row["user"]]]) for row in rows]))
    tgt_share = float(np.mean([row["target"] in top for row in rows]))
    return {"top_fraction": top_frac, "negatives_in_top": neg_share, "targets_in_top": tgt_share}


def inner(size):
    assert integrity.sha256_file(r.DATA) == r.DATA_SHA256
    os.makedirs(OUT, exist_ok=False)
    train, valid, test, usernum, itemnum = r.load_split()
    dev = dev_slice(train, valid)
    pop_valid = r.popularity(train, valid, itemnum, "valid")
    progress = os.path.join(OUT, "progress.jsonl")
    best = {"ndcg": -1.0, "epoch": None, "state": None}

    def on_epoch(epoch, model):
        if epoch not in EVAL_AT:
            return None
        rows, _ = r.evaluate({"sasrec": r.sasrec_scorer(model)}, dev, "valid", train, valid, test, itemnum, seed=100)
        ndcg = r.summarise(rows, ["sasrec"])["sasrec_sampled_ndcg10"]
        if ndcg > best["ndcg"]:
            best.update(ndcg=ndcg, epoch=epoch, state={k: v.clone() for k, v in model.state_dict().items()})
        integrity.append_progress(progress, {"epoch": epoch, "dev_valid_sampled_ndcg10": ndcg})
        return {"dev_valid_sampled_ndcg10": ndcg}

    model, history = r.train_sasrec(train, usernum, itemnum, EPOCHS, TRAIN_SEED, on_epoch)
    model.load_state_dict(best["state"])
    users = cohort(train, test, size)
    pop = r.popularity(train, valid, itemnum, "test")
    scorers = {"sasrec": r.sasrec_scorer(model), "poprec": r.poprec_scorer(pop),
               "transition": r.transition_scorer(r.transitions(train, valid, "test"), pop)}
    rows, negs = r.evaluate(scorers, users, "test", train, valid, test, itemnum, seed=NEG_SEED)
    with integrity.open_new(os.path.join(OUT, "per_user.jsonl"), "x") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    primary = r.relative_gain_bootstrap(rows, "sasrec", "poprec", N_BOOT, BOOT_SEED)
    lo, hi = primary["ci95_low"][2], primary["ci95_high"][2]
    full_hits = {n: int(sum(row[f"{n}_full_rank"] < 10 for row in rows)) for n in scorers}
    if min(full_hits["sasrec"], full_hits["poprec"]) < 200:
        verdict = "inconclusive (full-hit floor)"
    elif lo > MARGIN:
        verdict = "supported"
    elif hi < -MARGIN:
        verdict = "reversed"
    elif -MARGIN <= lo and hi <= MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    summary = {"selected_epoch_by_validation": best["epoch"], "cohort_size": len(users),
               **r.summarise(rows, list(scorers)), "primary": primary, "margin": MARGIN, "verdict": verdict, "full_hits": full_hits,
               "secondary_transition": r.relative_gain_bootstrap(rows, "sasrec", "transition", N_BOOT, BOOT_SEED + 1),
               "mechanism_check": mechanism_share(rows, negs, pop), "history": history}
    with integrity.open_new(os.path.join(OUT, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "history"}, indent=1))


def main():
    problems = preflight()
    if problems:
        print("refusing to run:", *problems, sep="\n  ")
        return 2
    os.makedirs(os.path.join(r.PKG, "results", "receipts"), exist_ok=True)
    receipt = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--inner"],
                                         os.path.join(r.PKG, "results", "receipts", "primary.json.gz"),
                                         cwd=r.PKG, timeout=3600, inputs=(r.DATA,))
    print(receipt["stdout"][-4000:])
    return 0 if receipt["returncode"] == 0 else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--inner"]:
        inner(COHORT_SIZE)
    else:
        sys.exit(main())
