---
created: 2026-12-06
type: audit
status: complete
tags: [absa, security, punctuator, dependency-review]
---

# punctuator2: security review

**Verdict: safe to use if we port the model and leave the code behind.** The code is not malicious and makes no network calls of its own. The risk is in two places: how it loads model files, and what it runs on. Theano and Python 2.7 are both abandoned. Running the original code in our pipeline would mean shipping an unpatched runtime that executes whatever the model file tells it to.

This is the punctuator the base project used in notebook 02, through its hosted demo. Repo: [ottokart/punctuator2](https://github.com/ottokart/punctuator2), cloned to `reference/clones/punctuator2`, last commit 2021-09-19 (README edit), last code change 2020-07-17, 46 commits, MIT license. I read every Python file and both example scripts.

## Findings

| # | Severity | Where | Issue |
|---|---|---|---|
| 1 | High | `models.py:62-63` | Model files load with `cPickle.load`. A pickle can run any code when loaded, so whoever made the model file can run code on our machine. |
| 2 | High | README line 21 | The pretrained models are only on a Google Drive folder. There's no checksum, no signature and no release asset, so we can't prove a download is the file the author uploaded. Combined with finding 1, this is the main attack path. |
| 3 | High | README "Requirements" | It needs Theano and Python 2.7. Theano's last PyPI release is 1.0.5, from 2020-07-27, and Python 2.7 stopped getting security fixes in 2020. Neither gets fixes, and Theano won't install against current numpy. |
| 4 | Medium | `models.py:137-141` | If a file called `We.pcl` exists in the working directory, it's silently unpickled as embeddings when a model is built. A stray or planted file runs code. |
| 5 | Medium | `data.py:66-70` | The training data loader calls `eval()` on every line of the converted data files. A tampered data file runs code. This only affects training, which we won't do. |
| 6 | Low | `models.py:65` | The model class is picked with `getattr(models, state["type"])`, using a value from the pickle. Finding 1 already allows worse, so this adds nothing new. |
| 7 | Low | `example/run.sh:1` | Downloads the training corpus over plain HTTP and pipes it straight into `tar`. That's open to tampering in transit and to path traversal from the archive. Training only. |
| 8 | Low | `example/dont_run_me...py:12` | Calls `nltk.download('punkt')` at runtime, a network fetch with no pinned version. Training only. |
| 9 | Info | no `requirements.txt` or `setup.py` | No dependency versions are pinned anywhere. |

How the base project used it had its own problem: it POSTed every review to `http://bark.phon.ioc.ee/punctuator` over plain HTTP. Review text went to a third party unencrypted. Running the model ourselves removes that.

## What's fine

- No network code in the library: no sockets, `urllib`, `subprocess` or `os.system`.
- Inference (`punctuator.py`, `play_with_model.py`) only reads stdin or the console and writes to a file or stdout.
- The model itself is small and readable: a bidirectional GRU with attention and late fusion. The whole forward pass is `models.py:180-220`.

## Recommendation

Keep the model and drop the code. The steps:

1. Download one pretrained model from the Drive folder, inside a throwaway container with no network after the download and nothing of ours mounted.
2. Before loading it, list every callable the pickle would invoke, using `pickletools` (the same check used on the base project's pickles). Continue only if the list is limited to numpy array constructors and plain Python types.
3. Load it there and save the weights and vocabularies as `.npz` plus JSON. Those formats hold data only, with no code.
4. Rewrite the forward pass from `models.py:180-220` in numpy, inside our pipeline. **Inferred:** around 100 lines, with no Theano and no pickle. Check it against the original on a few sentences inside the throwaway container.
5. Commit the converted weights' SHA-256 to the repo, and have the pipeline refuse a weights file that doesn't match.

The README lists a TensorFlow 2 reimplementation (`cadia-lvl/punctuation-prediction`). I haven't read it, so it's a lead only. A numpy port keeps the pipeline container smaller than pulling in TensorFlow.

## Status

All five steps are done. Steps 1 to 3 and 5, the download, the pickle inspection, the conversion and the pinned hashes, are logged in [model-setup.md](../reports/model-setup.md). Step 4 is `pipeline/punctuate/model.py`, and it matched the original Theano code word for word on 60 of 60 reviews ([F01-checks.md](../reports/F01-checks.md), A3).
