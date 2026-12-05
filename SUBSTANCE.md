# Substance

## What an expert learns

On Amazon Games with a 40-epoch SASRec, the 100-negative protocol roughly halves SASRec's relative NDCG@10 gain over PopRec (0.645 against 1.219 under full ranking, D 0.574, interval 0.383 to 0.792 over 27,000 users), and a training-free transition count model that loses to SASRec under sampling beats it under full ranking.

## Strongest objection

The SASRec here is undertrained: validation picked the last checkpoint (epoch 40) and its sampled Hit@10 is 0.7050 against the paper's 0.7410. A fully trained model could close part of the full-ranking gap to the transition model and change D. The result also rests on one dataset, one training seed and full-ranking hits from 554 to 1,440 of 27,000 users, and the realised half-width of 0.204 is just above the 0.20 the cohort was sized for.

## Auditor verdict

Accept. The finding is narrow and stated with its limits: one dataset, one seed, an undertrained SASRec (epoch 40 of 40 selected) and full-ranking hits for 554 to 1,440 of 27,000 users. The verdict follows the sealed rule, an independent validator recomputed 38 of 38 quantities, and a clean rerun matched for 27,000 of 27,000 users. The transition-model result is framed as a difference in setup, which is the right weight for it. (Auditor, 2026-12-02)
