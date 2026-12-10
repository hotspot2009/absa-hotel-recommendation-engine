# data

The review data lives here locally and is never committed. Only this file is tracked.

Every file below was copied from the base project, [hotspot2009/3162](https://github.com/hotspot2009/3162) (folder `codes/Stored Data/`). The docs and tools point at these local copies, not at the base project.

| Path | What | Used by |
|---|---|---|
| `raw/Hotel_Reviews_Sample.csv` | The base project's sample of the Kaggle European hotel reviews: 6,445 lines, 5,891 non-blank rows, 6 cities | `pipeline ingest` (stage s01) |
| `raw/Adjusted_Hotel_Info.csv` | 1,154 hotels with hand-fixed coordinates. s01 uses them when a review row has no `lat`/`lng` (30 rows in the sample). | stage s01 |
| `base-project/raw_review_input_file.txt` | 43,539 punctuated reviews, one per line: the input the base project fed its Java aspect extractor | the extractor parity report and the punctuation agreement report |
| `base-project/java_output.txt` | The Java extractor's `(opinion, aspect)` pairs for each line of the file above: the answer key | the extractor parity report |
| `incoming/` | New review batches to ingest, in the same column layout as the sample | dropped in by hand |

SHA-256 of the copies (the two CSVs taken on 2026-12-07, the two text files on 2026-12-10):

```
e082f26e2e941f946ba6cab6b7b3b866db2fdc66e3cf856bb4a4448830badaad  raw/Hotel_Reviews_Sample.csv
08ac3927b0f6c9319b303da3249ceb7b9df99498fcba1785ccd378b2ba6b7d87  raw/Adjusted_Hotel_Info.csv
fa472fe28ebb91d5865d51585836872fa056faf0fcb92c0ed706d0c81fe6f141  base-project/raw_review_input_file.txt
5d115777145e94fcd2a2974ce56f7fcbc86f43a93469a9ef7cb76646af15c903  base-project/java_output.txt
```

To check them, run `cd data && sha256sum -c` with the four lines above.

The base project's other stored files (its pickles, the jar, the notebooks) are described in [docs/research/base-project-notebooks.md](../docs/research/base-project-notebooks.md) and [docs/research/base-project-study.md](../docs/research/base-project-study.md), but nothing here reads them, so they were not copied. The pickles are untrusted: loading one can run code.
