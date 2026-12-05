# Environment

Python 3.12 with three pinned packages (torch 2.15.0, numpy 2.3.5, pytest 8.3.3), locked in `uv.lock`. CPU only.

Setup on a fresh machine with uv installed:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

The data file is not copied into this package. Clone the PyTorch port at the pinned commit into `private/code/` and check the hash:

```
git clone https://github.com/pmixer/SASRec.pytorch private/code/SASRec.pytorch
git -C private/code/SASRec.pytorch checkout 26a8fa880f312c3700f8dcca5512d5854b257f4e
shasum -a 256 private/code/SASRec.pytorch/python/data/Video.txt
# expect b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651
```

`src/recsys.py` turns NNPACK off and uses 4 threads; with NNPACK on, one training epoch took about 3 times longer on the Apple M4 Pro used here.
