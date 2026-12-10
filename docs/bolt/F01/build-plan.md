---
created: 2026-12-07
type: plan
status: complete
tags: [absa, build-plan, milestones]
---

# Build plan

This is the order to build [architecture.md](../../architecture.md) in, and the check that proves each step is done. Every step ends with something you can run. A step isn't done until its check passes and the output has been read.

## The shape

```
Step 0  foundation: compose, Flyway, the schema
          |
          +--> Track A  pipeline (Python)      A1 -> A2 -> A4 -> A6 -> A7 -> A8 -> A9 -> A10 -> A11
          |                                          A3 and A5 can be built alongside A2
          +--> Track B  API (Spring Boot)      B1 -> B2 -> B3       needs only the schema and openapi.yaml
          |
          +--> Track C  web (Vue)              C1 -> C2 -> C3 -> C4 -> C5    needs only openapi.yaml
          |
Step Z  integration: all three tracks together
```

After step 0, the three tracks don't depend on each other:
- **Track B** tests against a small hand-made fixture, migrated by the same Flyway files.
- **Track C** runs against a mock built from `openapi.yaml`'s examples.
- **Track A** writes the real data.

So the tracks can be built in separate sessions, even at the same time. Only step Z needs all three.

## Step 0: foundation

| # | Build | Done when |
|---|---|---|
| 0.1 | `docker-compose.yml` with `db` (Postgres) and `migrate` (Flyway), the `db/migrations/` folder, and `.gitignore` entries for `data/` | `docker compose up db migrate` ends with `migrate` exiting 0. A second run exits 0 with Flyway reporting the schema already up to date. |
| 0.2 | `V1__init.sql` with every table in architecture.md's schema, with primary keys, foreign keys, unique constraints and the `(hotel_id, aspect_id)` index | All 9 tables exist: `ingest_batches`, `pipeline_runs`, `cities`, `hotels`, `reviews`, `aspects`, `review_aspects`, `hotel_aspect_stats`, `recommendations`. `pg_constraint` lists the foreign keys. |

## Track A: pipeline

| # | Build | Done when |
|---|---|---|
| A1 | `pipeline` command line (`ingest <file>`, `rebuild [--from s02]`), the database connection, the run lock, `pipeline_runs` | A second run started during a first one exits with an error, names the running run, and writes nothing. A run killed mid-way is marked `failed` by the next run. |
| A2 | **s01 fit dataset** | On the sample, see the expected counts below this table. Ingesting the same file again is refused, by its SHA-256. |
| A3 | `punctuate/`: the numpy forward pass over `models/punctuator/weights.npz` | Output matches the original Theano model, word for word and mark for mark, on at least 50 review sentences. The original runs once, in a throwaway container with an old Python; that harness isn't shipped. A weights file whose hash doesn't match `models/SHA256SUMS` is refused. |
| A4 | **s02 clean reviews**: the apostrophe repair, then punctuation | Every review at stage 2 has `clean_text`. Unit tests cover the 9 apostrophe repairs from notebook 02. A soft check compares against the base project's punctuated text for the same reviews and reports the agreement rate only, because the base project used the 2019 hosted model. |
| A5 | `extract/`: the Python port of the Java extractor ([aspect-extractor.md](../../research/aspect-extractor.md)) | Unit tests pass for rules 1 to 4 and each negation test, on hand-built graphs. The parity report runs over the base project's 43,539-line answer key and gives the exact-match share, pair precision and recall, and the 50 worst lines. The pass mark is still open decision 2: the first run is in [extractor-parity.md](../../reports/extractor-parity.md), and no mark has been set. |
| A6 | **s03 aspect sentiment**: extraction, VADER, aspects inserted on first sight | Every stage-2 review reaches stage 3. Every opinion has an aspect, and every aspect came from an opinion. |
| A7 | **s04 build database**: increments into `hotel_aspect_stats` and `aspects.mention_count` | Rule 9 from [domain-model.md](../../domain-model.md): the stored stats equal a from-scratch `GROUP BY` over `review_aspects`, with zero differing rows. The same holds for mention counts. |
| A8 | **s05 rank**: plain average, touched pairs only | `recommendations` equals [ranking.md](../../research/ranking.md) section 2's query for every city and aspect. Ranks run 1..n with no gaps. Pairs a batch didn't touch are unchanged. |
| A9 | **Incremental test** | Split the sample by review date into two files: 29 Jul to 1 Aug, and 2 to 3 Aug. Ingesting them one after the other gives exactly the same `hotel_aspect_stats` and `recommendations` as ingesting the whole file into a fresh database. A batch that overlaps an earlier one adds 0 reviews. |
| A10 | **`pipeline rebuild`** | A rebuild straight after an ingest leaves every table identical. During the rebuild, a read query keeps returning the old data. Afterwards the foreign keys are still there and id sequences continue from the new maximum. |
| A11 | Pipeline image | Models are copied in, and their hashes are checked at startup. A deliberately corrupted model file stops the run with a clear message. |

**Expected counts after ingesting the sample (A2).** These are measured from `Hotel_Reviews_Sample.csv` on 2026-12-07:

| | Count | Why |
|---|---|---|
| Source rows (non-blank) | 5,891 | 6,445 lines including blanks |
| Non-empty halves | 10,051 | 11,782 halves, minus 1,731 that are `No Negative`, `No Positive` or blank |
| **Reviews stored** | **10,043** | 4 source rows are exact duplicates, so their 8 halves are stored once each |
| Hotels | 1,154 | 1,153 names. "Hotel Regina" exists in both Barcelona and Vienna, so it's 2 hotels. |
| Cities | 6 | |
| Hotels with coordinates | 1,154 | 30 rows have no `lat`/`lng`; `Adjusted_Hotel_Info.csv` fills them |

**Why the review count depends on the hash.** Short reviews repeat ("Nothing" appears 262 times), so `content_hash` is the hash of the whole source row plus which half it came from. Every narrower key merges different reviews by mistake; the counts per key are in [F01-checks.md](../../reports/F01-checks.md#content_hash-keys-compared).

## Track B: API

| # | Build | Done when |
|---|---|---|
| B1 | Spring Boot project, database connection, `spring.jpa.hibernate.ddl-auto=validate` | The app starts against a Flyway-migrated database. Changing an entity so it no longer matches its table makes startup fail. |
| B2 | The 4 endpoints in [openapi.yaml](../../openapi.yaml), with a small SQL fixture: 2 cities, about 10 hotels, a few aspects and reviews | Integration tests run against a real Postgres, migrated by the same `db/migrations/` files, and cover every endpoint, including `bad_request`, `unknown_city`, `unknown_aspect` and `unknown_hotel`. Every response is checked against `openapi.yaml` by an OpenAPI validator in the tests (swagger-request-validator-core 3.0.0). |
| B3 | Paging and edge cases | A page past the last returns empty `rows` with the right `total`. A known aspect no hotel in the city mentions returns `total: 0` and `cityAverage: null`. A hotel without coordinates comes back with `lat`/`lng` null. |

## Track C: web

| # | Build | Done when |
|---|---|---|
| C1 | Vue project, plain JavaScript, served by nginx with `/api` proxied, plus a mock API built from `openapi.yaml`'s examples | The app loads against the mock. Switching to the real API needs only the proxy target to change. |
| C2 | Search view: aspect autocomplete, example chips, the location step (pin, city plate, pick a city) | Matches [ui-reference/index.html](ui-reference/index.html) and [DESIGN.md](../../../DESIGN.md). A pin more than 30 km from every city shows the "no city here" plate. |
| C3 | Results view: query bar, map with markers for the current page, the timetable board, pager at 10 per page | Board, markers and pager stay in step across pages. On phones the list/map toggle shows one pane at a time. |
| C4 | Hotel dialog: score against the city average, strongest and weakest aspects, best reviews with the aspect highlighted in the view | It matches the reference, minus the sentiment split and reviewer details ([backlog.md](backlog.md), items 1 and 2). |
| C5 | Loading, empty, error and unknown-aspect states, and the accessibility pass | The whole flow works by keyboard alone, with a visible focus ring every step. Computed-style checks pass at 1280, 960 and 640 px wide. The impeccable design detector reports nothing. The rust-on-error-surface pair (4.46:1, flagged in DESIGN.md) is fixed to at least 4.5:1. |

## Step Z: integration

| # | Build | Done when |
|---|---|---|
| Z1 | Everything in one `docker compose up` | From a fresh clone with `data/raw/` and `models/` in place:<br>1. `docker compose up`, then `docker compose run --rm pipeline ingest data/raw/Hotel_Reviews_Sample.csv`.<br>2. Search "room" in London: a ranked list of hotels appears.<br>3. Open a hotel: its dialog shows reviews from the real data.<br>4. The API's responses validate against `openapi.yaml`. |
| Z2 | Live update | With the stack running, ingest A9's second file. The UI shows the updated ranking on the next search, with no restart. |

## Decisions that don't block the build

1. **Minimum mentions before a hotel is ranked** (s05). Build with no minimum, so a hotel with one mention is ranked. Adding one later is a one-line filter plus a rebuild.
2. **Extractor pass mark and which quirks to fix.** The first parity report is in [extractor-parity.md](../../reports/extractor-parity.md); both are still to decide.
3. **How the pipeline is triggered.** By hand, as in Z1, until decided otherwise.
