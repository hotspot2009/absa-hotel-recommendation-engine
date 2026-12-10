---
created: 2026-12-07
type: audit
status: complete
tags: [absa, performance, stanza, memory, punctuator]
---

# Performance: speed and memory measured during bolt F01

All on one machine: Intel i7-1165G7 (4 cores, 8 threads), Docker Desktop on Windows with an 8 GB VM. Measured on 2026-12-07. The rules these numbers led to are in [AGENTS.md](../../AGENTS.md).

## Stanza parsing (extractor, stage s03)

At Stanza's default batch settings:

| Run | Result |
|---|---|
| 50 reviews (701 words), single document, 1 torch thread | 39.8 s: tokenize 0.4 s, POS about 13 s, depparse about 26 s |
| The same, 4 torch threads | 31.4 s |
| 200 reviews (3,152 words), bulk, 4 threads | 159.4 s, about 20 words/s |
| 3 processes of 1 thread, 50 reviews each, side by side | 2,430 words in about 96 s, about 25 words/s in total |
| Parity report, 1,000 answer-key lines (about 22 words each) | 1,340 s and 1,480 s on two runs |

Threads and processes barely change the total, so about 20 to 25 words/s is the machine's ceiling at these settings. Torch itself ran at about 31 GFLOPS on 1000x1000 matrix products, so the slowness comes from Stanza's character language models, not a broken install.

## Stanza memory

Batch 2's first ingest was killed twice by the VM's kernel (`Out of memory: Killed process ... python`, about 6 GB resident), both times on the same 200-review chunk. Peak memory for that chunk in bulk mode, capped at 5 GB:

| Processors and settings | Peak | Time |
|---|---|---|
| tokenize, mwt | 453 MB | 4 s |
| + pos | 1,681 MB | 57 s |
| + lemma | 1,770 MB | 54 s |
| + depparse, defaults | above 5 GB, killed | |
| + depparse, `pos_batch_size=1000, depparse_batch_size=1000` | 3,909 MB | 144 s |
| + depparse, both at 300 | 3,304 MB | 156 s |
| + depparse, `depparse_batch_size=1000, depparse_min_length_to_batch_separately=60` | **1,908 MB** | **122 s** |

Parsed one review at a time, the same chunk stayed near 1.1 GB. The last row is what `pipeline/extract/extractor.py` uses. With it, the rest of batch 2 (3,505 reviews) ingested in 21 min 4 s, with at most 1,036 MB resident between chunks.

**Estimate, not measured:** at that rate the whole sample (10,043 reviews) takes about an hour. Batch 1's 4,138 reviews ran at the default settings, and its time wasn't recorded.

## Punctuator (stage s02)

| Run | Result |
|---|---|
| 300 reviews, batched by length vs one at a time | 7.6 s vs 8.4 s, identical output |
| 500 reviews, `OPENBLAS_NUM_THREADS=1` | 17.1 s |
| 500 reviews, OpenBLAS's default threads, in a live ingest | about 4 minutes, with another CPU-heavy container running |

So OpenBLAS's own threads made s02 about 14 times slower on these small matrices. The comparison isn't perfectly clean, because the slow run shared the CPU with the Theano check.

## API

Spring Boot started in 80.1 s on this machine. Until then, nginx answers `/api/*` with 502.
