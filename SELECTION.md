# Paper selection

Checked 2026-12-01. Quick depth: at most 2 candidates, first one that passes the feasibility gate wins. The professor has not named or offered a paper.

Feasibility gate: CPU-only Apple laptop (Apple M4 Pro, 14 cores), free tools, pip-installable code, public data, primary experiment plus its clean rerun under 30 minutes (about 15 minutes each, estimated conservatively), no compile-from-source toolchain, no wall-clock timing study.

## Candidate 1: Self-Attentive Sequential Recommendation (SASRec)

- Venue and year: IEEE ICDM 2018, long paper ("Accepted by ICDM'18 as a long paper", arXiv comments).
- Authors: Wang-Cheng Kang, Julian McAuley. McAuley is the last (senior) author of 2.
- Affiliation: both authors listed as "UC San Diego" on page 1 of arXiv 1808.09781v1; Kang was McAuley's PhD student (homepage lab graduates list: "Wang-Cheng Kang, 2020").
- Open access: https://arxiv.org/abs/1808.09781 (v1, 10 pages).
- Code:
  - Authors' code: https://github.com/kang205/SASRec at commit e3738967fddab206d6eeb4fda433e7a7034dd8b1, Apache License 2.0 (LICENSE file read). Written for TensorFlow 1.12 and Python 2, which do not install on this laptop.
  - PyTorch port linked from the authors' README: https://github.com/pmixer/SASRec.pytorch at commit 26a8fa880f312c3700f8dcca5512d5854b257f4e, Apache License 2.0 (LICENSE file read). Needs only pip `torch` and `numpy`.
- Data: preprocessed Amazon Games file `data/Video.txt` ships in both repos (identical, sha256 b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651). Counted locally: 31,013 users, 23,715 items, 287,107 actions, which matches the paper's Table II row for Amazon Games (31,013 users, 23,715 items, 0.3M actions). The file is derived from the Amazon review data published by McAuley's lab (http://jmcauley.ucsd.edu/data/amazon/); the repos distribute it under their Apache 2.0 license, and the upstream review data is offered for research use. The redistribution terms of the upstream data are not stated in a LICENSE file; the study uses it only for research and does not redistribute it beyond the original repos.
- Gate result:
  - Authorship: pass.
  - Access: pass (arXiv PDF).
  - Artifact: pass (Apache 2.0 code, pip only).
  - Data: pass (public, 3.2 MB, in the repo).
  - Compute fit: pass by estimate. Model is 2 blocks, d = 50, n = 50 on Games; one epoch is 243 batches of 128. The paper reports 1.7 s per epoch on a GPU for ML-1M with n = 200 (Section IV-G); Games at n = 50 is a smaller per-step workload. Estimate for this CPU: a few seconds per epoch, so 100 to 200 epochs plus evaluation on 10,000 sampled users fits in about 15 minutes. This is an estimate, not a measurement; the baseline stage must time a short run first.
  - Scale: the primary result (Table III, Games row) runs at full published scale; no reduction needed.
  - Overall: PASS.
- Result to reproduce: Table III, Amazon Games row. SASRec Hit@10 0.7410 and NDCG@10 0.5360 against PopRec 0.4724 and 0.2779, with 100 sampled negatives per user and leave-last-out splits.
- Substance scores:
  - Scientific value 26/30: one of the most cited sequential recommenders; later work argues that sampled metrics such as its 100-negative Hit@10 can rank models differently from full ranking (Krichene and Rendle, "On Sampled Metrics for Item Recommendation", KDD 2020), which gives a concrete angle to test.
  - Centrality 22/25: core recommender-systems work from his group.
  - Headroom 15/20: known follow-ups exist (full-ranking evaluation, loss choice), so a new angle needs a novelty check.
  - Scale invariance 14/15: the published experiment already runs at full size on a CPU.
  - Application and fit 8/10: next-item recommendation maps to personalization in Harsh's area line.
  - Total: 85/100.

## Candidate 2: Translation-based Recommendation (TransRec)

- Venue and year: ACM RecSys 2017 (arXiv 1707.02410, "9 pages, 5 figures").
- Authors: Ruining He, Wang-Cheng Kang, Julian McAuley (last author of 3), per the arXiv abstract page.
- Not evaluated further: candidate 1 passed the gate first, so code, license and compute checks were not done for this paper. No scores are assigned.

## Chosen paper

Chosen paper: Self-Attentive Sequential Recommendation (Kang and McAuley, ICDM 2018, arXiv 1808.09781v1). It is the first candidate and it passes every gate item: Apache 2.0 code that installs with pip, public data whose statistics match the paper, and a primary experiment estimated to run in about 15 minutes on this CPU at full published scale.
