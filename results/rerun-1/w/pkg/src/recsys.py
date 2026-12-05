"""Data split, training loop and scoring for the sampled versus full-ranking study.

The split and the 100-negative sampled protocol follow pmixer/SASRec.pytorch python/utils.py
(commit 26a8fa8); sampling here uses one seeded generator so runs repeat exactly.
"""
import os
import sys
import time
from collections import defaultdict
from types import SimpleNamespace

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sasrec_model import SASRec  # noqa: E402

# NNPACK makes the kernel-1 Conv1d about 3x slower on this CPU; 4 threads timed fastest (1 Dec).
torch.backends.nnpack.set_flags(False)
torch.set_num_threads(4)

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "code", "SASRec.pytorch", "python", "data", "Video.txt")
DATA_SHA256 = "b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651"

CONFIG = dict(maxlen=50, hidden_units=50, num_blocks=2, num_heads=1, dropout_rate=0.5,
              lr=0.001, batch_size=128, norm_first=True, device="cpu")


def load_split(path=DATA):
    seqs = defaultdict(list)
    usernum = itemnum = 0
    with open(path) as f:
        for line in f:
            u, i = map(int, line.split())
            seqs[u].append(i)
            usernum, itemnum = max(usernum, u), max(itemnum, i)
    train, valid, test = {}, {}, {}
    for u, s in seqs.items():
        if len(s) < 4:
            train[u], valid[u], test[u] = list(s), [], []
        else:
            train[u], valid[u], test[u] = s[:-2], [s[-2]], [s[-1]]
    return train, valid, test, usernum, itemnum


def history_for(stage, train, valid, u):
    """Items the model may see when predicting the given stage's target."""
    return train[u] if stage == "valid" else train[u] + valid[u]


def popularity(train, valid, itemnum, stage):
    counts = np.zeros(itemnum + 1, dtype=np.float64)
    for u in train:
        for i in history_for(stage, train, valid, u):
            counts[i] += 1
    counts[0] = -np.inf
    return counts


def transitions(train, valid, stage):
    table = defaultdict(lambda: defaultdict(int))
    for u in train:
        h = history_for(stage, train, valid, u)
        for a, b in zip(h[:-1], h[1:]):
            table[a][b] += 1
    return table


def left_pad(seq, maxlen):
    out = np.zeros(maxlen, dtype=np.int64)
    tail = seq[-maxlen:]
    if tail:
        out[-len(tail):] = tail
    return out


def train_batch(rng, train, users, maxlen, itemnum):
    seq = np.zeros((len(users), maxlen), dtype=np.int64)
    pos = np.zeros_like(seq)
    neg = np.zeros_like(seq)
    for row, u in enumerate(users):
        items = train[u]
        seen = set(items)
        idx = maxlen - 1
        nxt = items[-1]
        for i in reversed(items[:-1]):
            seq[row, idx], pos[row, idx] = i, nxt
            t = int(rng.integers(1, itemnum + 1))
            while t in seen:
                t = int(rng.integers(1, itemnum + 1))
            neg[row, idx] = t
            nxt = i
            idx -= 1
            if idx < 0:
                break
    return seq, pos, neg


def build_model(usernum, itemnum, seed):
    torch.manual_seed(seed)
    args = SimpleNamespace(**CONFIG)
    model = SASRec(usernum, itemnum, args)
    for _, p in model.named_parameters():
        try:
            torch.nn.init.xavier_normal_(p.data)
        except ValueError:
            pass
    model.pos_emb.weight.data[0, :] = 0
    model.item_emb.weight.data[0, :] = 0
    return model


def train_sasrec(train, usernum, itemnum, epochs, seed, on_epoch=None):
    """Train with the paper's loss (BCE, one sampled negative per step). on_epoch(epoch, model) may return a dict."""
    rng = np.random.default_rng(seed)
    model = build_model(usernum, itemnum, seed)
    opt = torch.optim.Adam(model.parameters(), lr=CONFIG["lr"], betas=(0.9, 0.98))
    bce = torch.nn.BCEWithLogitsLoss()
    trainable = np.array([u for u in train if len(train[u]) > 1])
    bs = CONFIG["batch_size"]
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        t0 = time.time()
        order = rng.permutation(trainable)
        total = 0.0
        for start in range(0, len(order), bs):
            seq, pos, neg = train_batch(rng, train, order[start:start + bs], CONFIG["maxlen"], itemnum)
            pl, nl = model(None, seq, pos, neg)
            mask = torch.from_numpy(pos != 0)
            loss = bce(pl[mask], torch.ones_like(pl[mask])) + bce(nl[mask], torch.zeros_like(nl[mask]))
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item()
        rec = {"epoch": epoch, "loss_sum": round(total, 4), "seconds": round(time.time() - t0, 2)}
        if on_epoch is not None:
            extra = on_epoch(epoch, model)
            if extra:
                rec.update(extra)
        history.append(rec)
    return model, history


def sasrec_scorer(model):
    def score(histories):
        model.eval()
        seqs = np.stack([left_pad(h, CONFIG["maxlen"]) for h in histories])
        with torch.no_grad():
            feats = model.log2feats(seqs)[:, -1, :]
            return (feats @ model.item_emb.weight.T).numpy().astype(np.float64)
    return score


def poprec_scorer(pop):
    def score(histories):
        return np.tile(pop, (len(histories), 1))
    return score


def transition_scorer(table, pop):
    tie = pop.copy()
    tie[0] = 0.0
    tie = tie / (tie.max() + 1.0)
    def score(histories):
        out = np.tile(tie, (len(histories), 1))
        out[:, 0] = -np.inf
        for r, h in enumerate(histories):
            for b, c in table.get(h[-1], {}).items():
                out[r, b] += c
        return out
    return score


def ranks_for(scores, target, exclude, negatives):
    """Fractional rank (ties split in half) of the target among full catalogue and among sampled negatives."""
    s = scores.copy()
    t = s[target]
    s[list(exclude)] = -np.inf
    s[0] = -np.inf
    s[target] = -np.inf
    full = float((s > t).sum() + 0.5 * (s == t).sum())
    ns = scores[negatives]
    sampled = float((ns > t).sum() + 0.5 * (ns == t).sum())
    return full, sampled


def metrics_at_10(rank):
    hit = 1.0 if rank < 10 else 0.0
    ndcg = 1.0 / np.log2(rank + 2.0) if rank < 10 else 0.0
    return hit, ndcg


def draw_negatives(rng, itemnum, rated, k=100):
    out = []
    while len(out) < k:
        t = int(rng.integers(1, itemnum + 1))
        if t not in rated:
            out.append(t)
    return np.array(out, dtype=np.int64)


def evaluate(scorers, users, stage, train, valid, test, itemnum, seed, batch=512):
    """Per-user ranks for each scorer. The same sampled negatives are shared by every scorer for a user."""
    rng = np.random.default_rng(seed)
    target_of = valid if stage == "valid" else test
    negs = {}
    for u in users:
        rated = set(train[u]) | {0}
        negs[u] = draw_negatives(rng, itemnum, rated)
    rows = {u: {"user": int(u), "target": int(target_of[u][0])} for u in users}
    for name, scorer in scorers.items():
        for start in range(0, len(users), batch):
            chunk = users[start:start + batch]
            hists = [history_for(stage, train, valid, u) for u in chunk]
            sc = scorer(hists)
            for r, u in enumerate(chunk):
                exclude = set(hists[r])
                full, sampled = ranks_for(sc[r], target_of[u][0], exclude, negs[u])
                rows[u][f"{name}_full_rank"] = full
                rows[u][f"{name}_sampled_rank"] = sampled
    return [rows[u] for u in users], negs


def summarise(rows, names):
    out = {"n_users": len(rows)}
    for name in names:
        for kind in ("full", "sampled"):
            hn = np.array([metrics_at_10(r[f"{name}_{kind}_rank"]) for r in rows])
            out[f"{name}_{kind}_hit10"] = float(hn[:, 0].mean())
            out[f"{name}_{kind}_ndcg10"] = float(hn[:, 1].mean())
    return out


def per_user_ndcg(rows, name, kind):
    return np.array([metrics_at_10(r[f"{name}_{kind}_rank"])[1] for r in rows])


def relative_gain_bootstrap(rows, treat, ctrl, n_boot, seed):
    """Paired bootstrap over users of (full relative NDCG gain) minus (sampled relative NDCG gain)."""
    tf, cf = per_user_ndcg(rows, treat, "full"), per_user_ndcg(rows, ctrl, "full")
    ts, cs = per_user_ndcg(rows, treat, "sampled"), per_user_ndcg(rows, ctrl, "sampled")
    rng = np.random.default_rng(seed)
    n = len(rows)
    def stat(idx):
        g_full = tf[idx].mean() / cf[idx].mean() - 1.0
        g_samp = ts[idx].mean() / cs[idx].mean() - 1.0
        return g_full, g_samp, g_full - g_samp
    point = stat(np.arange(n))
    boots = np.array([stat(rng.integers(0, n, n)) for _ in range(n_boot)])
    lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
    return {"full_rel_gain": point[0], "sampled_rel_gain": point[1], "difference": point[2],
            "ci95_low": [float(x) for x in lo], "ci95_high": [float(x) for x in hi],
            "boot_sd_difference": float(boots[:, 2].std(ddof=1))}
