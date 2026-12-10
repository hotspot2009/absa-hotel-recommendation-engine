---
created: 2026-12-07
type: audit
status: complete
tags: [absa, models, punctuator, stanza, provenance]
---

# Model setup: how the model files were fetched, checked and converted

This is the log of getting the two models into `models/`. Why they're used this way is in [punctuator2-security.md](../research/punctuator2-security.md) and [aspect-extractor.md](../research/aspect-extractor.md). How to check the files today is in [models/README.md](../../models/README.md).

## Punctuator (punctuator2 demo model), 2026-12-07

Steps 1 to 3 and 5 of the security review's recommendation:

1. **Download.** The Drive folder holds three models: `Demo-Europarl-EN.pcl` (137.8 MB), `INTERSPEECH-T-BRNN.pcl` (69.2 MB) and `INTERSPEECH-T-BRNN-pre.pcl` (172.2 MB). I took only the demo model, which is the one the hosted demo served, and that's what the base project called. It was downloaded with curl inside a throwaway container, with only an empty folder mounted. The file is 144,456,098 bytes, matching Drive's listing, with SHA-256 `1e90a6e9f556c2653e4ad73ba9f56f8c2eb30171ac05375c7972047325cd798a`.
   - Drive shows this file as modified on 30 Oct 2023, after the repo's last commit. It may not be byte-identical to what the demo ran in 2019. We can't check that, because the original was never published with a hash.
2. **Inspect.** I walked the pickle's opcodes in a container with networking off and the file mounted read-only. The only callables it names are `numpy.core.multiarray._reconstruct`, `numpy.core.multiarray.scalar`, `numpy.ndarray` and `numpy.dtype`, which are array constructors only.
3. **Convert.** `tools/convert_punctuator2.py` loads the pickle with an unpickler that allows only those four names and aborts on anything else. It ran offline. It writes `models/punctuator/`:
   - `weights.npz`: 29 arrays in the parameter order from `models.py:173-178`. Shapes match the model code: 256 hidden units, 256-dim embeddings, 62,066-word vocabulary, 8 punctuation classes. It loads with `allow_pickle=False` and has no object arrays.
   - `vocab.json`: the word and punctuation vocabularies.
   - `meta.json`: source hash, sizes, epoch 2, and the validation perplexity history.

   The optimizer state (`gsums`) and RNG state are training-only and were dropped. That's why the result is 68 MB instead of 138 MB.
4. **Port.** Step 4, the numpy forward pass, is `pipeline/punctuate/model.py`. Its check against the original Theano code is in [F01-checks.md](F01-checks.md), step A3.
5. **Pin.** `models/SHA256SUMS` (tracked in git) holds the hashes of the converted files. The model files themselves are git-ignored.

## Stanza 1.15.1 English, 2026-12-07

`stanza.download("en", processors="tokenize,pos,lemma,depparse")` fetched 326 MB into `models/stanza/`: tokenize, mwt, pos, lemma and depparse, plus the pretrained embeddings and character models they depend on. Stanza took its model list from `raw.githubusercontent.com/stanfordnlp/stanza-resources` and the models from `huggingface.co/stanfordnlp/stanza-en`, and checked each file against an MD5 in that list. Their SHA-256 hashes went into `models/SHA256SUMS`.
