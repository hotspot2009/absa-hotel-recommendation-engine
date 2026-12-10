---
created: 2026-12-07
type: audit
status: complete
tags: [absa, bolt-f01, checks, verification]
---

# F01 checks: what each build-plan check returned

Every step of [bolt F01's build plan](../bolt/F01/build-plan.md) ends with a check you can run. This is what each one gave when it ran on 2026-12-07, before the first code commit (`d140e89`). The machine is described in [performance.md](performance.md).

## Design-phase checks (Postgres 16)

| What | Result |
|---|---|
| Run lock | While one session held `pg_try_advisory_lock`, a second session got `false`. It got `true` after the first session exited. |
| Rebuild copy-swap | A staging table made with `CREATE TABLE ... (LIKE ... INCLUDING ALL)` had 0 foreign keys. After the swap, the live table still had its foreign key and the new rows, and its id sequence continued from the new maximum. |
| Ranking code ([ranking.md](../research/ranking.md)) | The Python and the SQL for the Bayesian average gave identical results on the made-up data: C = 0.0968, then B, C, A, D, E. |

## `content_hash` keys compared

Measured on `Hotel_Reviews_Sample.csv`, where short reviews repeat ("Nothing" appears 262 times). How many different reviews each candidate key would merge by mistake:

| Key | Reviews merged by mistake |
|---|---|
| text only | 790 |
| hotel + text | 89 |
| hotel + date + half + text | 41 |
| whole source row + which half | 8, all from the 4 duplicate rows, so correct |

The build uses the last key ([architecture.md](../architecture.md), s01).

## Step 0: foundation

| Step | Result |
|---|---|
| 0.1 | `docker compose up --exit-code-from migrate db migrate`, twice on a fresh volume. The first run applied V1 and exited 0; the second reported the schema up to date and exited 0. |
| 0.2 | 9 tables, 13 foreign keys, every unique constraint in the spec, and the `(hotel_id, aspect_id)` index. In a rolled-back transaction, an explicit id 500 copied into `aspects` and the next generated id was 501. |

## Track A: pipeline

| Step | Result |
|---|---|
| A1 | `test_a1_run_lock.py`: a second run is refused, names the running one and writes nothing; a SIGKILLed run is marked failed by the next. Also seen live: a killed ingest was marked failed, and rerunning it resumed the batch. |
| A2 | `test_a2_fit_dataset.py`: 10,043 reviews, 1,154 hotels, 6 cities, every hotel with coordinates, and the same file refused by its SHA-256. |
| A3 | The numpy port against punctuator2's own Theano GRU class (Theano 1.0.5 on Python 3.7, in a throwaway container), with our converted weights loaded into it: **60 of 60 reviews identical**, word for word and mark for mark. 10 of the 60 were longer than 50 words, so the windowing is covered; the longest had 221. |
| A4 | The 9 apostrophe repairs pass their tests. Soft check: [punctuation-agreement.md](punctuation-agreement.md). |
| A5 | 17 rule tests pass on hand-built graphs. Parity on 1,000 random answer-key lines (seed 2019): 44.9% of lines exact, precision 70.0%, recall 71.1% before the relative-clause copy was added; 45.6%, 71.3% and 72.4% after. Full report: [extractor-parity.md](extractor-parity.md). The pass mark is still open. |
| A6 to A10 | `test_a6_to_a10_pipeline.py`, 5 passed in 88 s, replaying the punctuation and extractor output of the Z1 run. A9: batch 1 then batch 2 gave the same `hotel_aspect_stats` and `recommendations` as a fresh full load, an overlapping file added 0 reviews, and pairs batch 2 didn't touch were unchanged. A10: a rebuild straight after an ingest left every table identical, kept all 13 foreign keys, and the id sequences continued from the new maximum. |
| A11 | The shipped image's model hashes match `SHA256SUMS`. A corrupted `vocab.json` stopped `ingest` with exit 1 and a clear message, before any database connection. |

## Track B: API

| Step | Result |
|---|---|
| B1 to B3 | `mvn verify`: 15 tests pass. 14 integration tests cover every endpoint and error code against a real Postgres migrated from `db/migrations`, with every response validated against `openapi.yaml`. The 15th starts the app with a mismatched entity and checks that startup fails. |

## Track C: web

| Step | Result |
|---|---|
| C1 to C5 | Checked in the browser against the mock API: the full flow, the unknown-aspect, empty, error and past-the-last-page states, the whole flow by keyboard with a 3px focus ring at every stop, computed styles at 1280, 960 and 640 px with no sideways overflow, and the dialog full-screen at 640 px. The impeccable design detector reported nothing. Error text on the error tint measures 5.17:1. |

## Step Z: integration

| Step | Result |
|---|---|
| Z1 | `docker compose up -d`, then `docker compose run --rm pipeline ingest` on the two date batches, then on `data/raw/Hotel_Reviews_Sample.csv`, which registered as batch 3 and added 0 reviews. The database held 10,043 reviews, all at stage 5, and 1,154 hotels. Through nginx, "room" and "breakfast" in London ranked 281 and 169 hotels, and the dialog showed real reviews. `LiveContractCheck` validated 10 live responses against `openapi.yaml`. |
| Z2 | With the API and web containers running and not restarted, "room" in London went from 114 ranked hotels after batch 1 to 281 after batch 2, with a new top five. |

## Full suites, after the last code change

Pipeline: 36 passed against `absa_test`. API: `mvn verify` exited 0.
