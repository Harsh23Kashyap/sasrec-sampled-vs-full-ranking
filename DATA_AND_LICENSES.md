# Data and licenses

| Item | Source | License | Use here |
|---|---|---|---|
| Amazon Games sequences, `Video.txt` (sha256 b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651) | https://github.com/pmixer/SASRec.pytorch at commit 26a8fa880f312c3700f8dcca5512d5854b257f4e, `python/data/Video.txt`; derived from the Amazon review data released by McAuley's group | The repository is Apache License 2.0; the review data's own terms are set by its publishers | Read from a local clone; not copied into this package or the public release |
| SASRec model class, `src/sasrec_model.py` | Same repository and commit | Apache License 2.0 | Copied unmodified except for a header |
| Paper: Kang and McAuley, "Self-Attentive Sequential Recommendation", ICDM 2018, arXiv 1808.09781v1 | https://arxiv.org/abs/1808.09781 | arXiv distribution license | Read; numbers quoted from Table III; PDF not redistributed |
| Original TensorFlow code | https://github.com/kang205/SASRec at commit e3738967 | Apache License 2.0 | Read for reference; not copied |
| Our code (src/recsys.py, scripts/, tests/, validate/, website/) | This package | MIT (`LICENSE`) | |
| Python packages: torch 2.15.0, numpy 2.3.5, pytest 8.3.3 | PyPI, locked in `environment/uv.lock` | BSD-style (torch, numpy), MIT (pytest) | Installed, not copied |
| Site build: vite, typescript | npm, locked in `website/package-lock.json` | MIT, Apache License 2.0 | Installed, not copied |
| Unslop signs list | https://heydamir.design/unslop, commit 620163e | CC BY 4.0 | Used as a review checklist; no text copied |
