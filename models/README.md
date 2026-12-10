# models

Model files live here locally and are not committed. `SHA256SUMS` is committed, and the pipeline refuses files that don't match it.

| Folder | What | How it got here |
|---|---|---|
| `punctuator/` | punctuator2 demo model (Europarl EN) as `weights.npz` + `vocab.json` + `meta.json` | Downloaded `Demo-Europarl-EN.pcl` from the author's Google Drive, then converted offline with `tools/convert_punctuator2.py`. Why: [docs/research/punctuator2-security.md](../docs/research/punctuator2-security.md). |
| `stanza/` | Stanza 1.15.1 English: tokenize, mwt, pos, lemma, depparse (326 MB) | `stanza.download("en", processors="tokenize,pos,lemma,depparse")`. Loaded weights-only, so the pickled `.pt` files can't run code ([docs/research/aspect-extractor.md](../docs/research/aspect-extractor.md)). |

To check the files:

```
cd models && sha256sum -c SHA256SUMS
```

How each file was downloaded, inspected and converted, with sizes and source hashes, is in [docs/reports/model-setup.md](../docs/reports/model-setup.md).
