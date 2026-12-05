import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import recsys as r  # noqa: E402
import run_primary as rp  # noqa: E402


def test_split_matches_table_ii():
    train, valid, test, usernum, itemnum = r.load_split()
    assert (usernum, itemnum) == (31013, 23715)
    assert sum(len(train[u]) + len(valid[u]) + len(test[u]) for u in train) == 287107


def test_ranks_split_ties_and_exclude_history():
    scores = np.array([-np.inf, 5.0, 3.0, 3.0, 9.0, 1.0])
    full, sampled = r.ranks_for(scores, target=2, exclude={4}, negatives=np.array([1, 3, 5]))
    assert full == 1.5
    assert sampled == 1.5


def test_metrics_at_10():
    assert r.metrics_at_10(0) == (1.0, 1.0)
    assert r.metrics_at_10(10) == (0.0, 0.0)


def test_negatives_avoid_rated_items():
    rng = np.random.default_rng(0)
    negs = r.draw_negatives(rng, 20, {0, 1, 2, 3}, k=100)
    assert len(negs) == 100 and not set(negs.tolist()) & {0, 1, 2, 3}


def test_relative_gain_is_zero_when_models_match():
    rows = [{"user": u, "target": 1, "a_full_rank": u % 12, "b_full_rank": u % 12,
             "a_sampled_rank": u % 5, "b_sampled_rank": u % 5} for u in range(50)]
    out = r.relative_gain_bootstrap(rows, "a", "b", 50, 0)
    assert out["difference"] == pytest.approx(0.0)


def test_preflight_refuses_without_seal(tmp_path):
    assert rp.preflight(str(tmp_path), str(tmp_path / "out")) == ["no seal at results/freeze.json"]


def test_preflight_refuses_changed_file_and_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    seal = {"files": {"a.txt": "0" * 64}}
    (tmp_path / "results" / "freeze.json").write_text(json.dumps(seal))
    (tmp_path / "out").mkdir()
    problems = rp.preflight(str(tmp_path), str(tmp_path / "out"))
    assert "changed: a.txt" in problems
    assert any("never overwritten" in p for p in problems)


def test_cohort_is_deterministic():
    train, valid, test, *_ = r.load_split()
    assert rp.cohort(train, test, 500) == rp.cohort(train, test, 500)
    assert len(rp.cohort(train, test, 500)) == 500
