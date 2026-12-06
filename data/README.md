# data

The review data lives here locally and is never committed. Only this file is tracked.

| Path | What | Where it comes from |
|---|---|---|
| `raw/Hotel_Reviews_Sample.csv` | The 3162 sample of the Kaggle European hotel reviews: 6,445 lines, 5,891 non-blank rows, 6 cities | `hotspot2009/3162`, `codes/Stored Data/Hotel_Reviews_Sample.csv` |
| `raw/Adjusted_Hotel_Info.csv` | 1,154 hotels with hand-fixed coordinates. s01 uses them when a review row has no `lat`/`lng` (30 rows in the sample). | `hotspot2009/3162`, `codes/Stored Data/Adjusted_Hotel_Info.csv` |
| `incoming/` | New review batches to ingest, in the same column layout as the sample | dropped in by hand |

SHA-256 of the copies taken on 2026-12-07:

```
e082f26e2e941f946ba6cab6b7b3b866db2fdc66e3cf856bb4a4448830badaad  raw/Hotel_Reviews_Sample.csv
08ac3927b0f6c9319b303da3249ceb7b9df99498fcba1785ccd378b2ba6b7d87  raw/Adjusted_Hotel_Info.csv
```

To check them, run `cd data && sha256sum -c` with the two lines above.
