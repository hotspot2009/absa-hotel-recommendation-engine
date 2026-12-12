---
created: 2026-12-06
type: reference
status: complete
tags: [absa, architecture, docker, postgres, spring-boot, vue]
---

# Architecture

There are two halves. A Python pipeline reads raw reviews, transforms them in the same steps as the base project's notebooks 01 to 05, and writes the results to PostgreSQL. A Spring Boot API reads those tables, and a Vue app shows them on a map. Docker Compose runs all of it.

The pipeline is the only thing that writes data; the API and UI only read. New reviews can arrive at any time. The pipeline processes only the new ones and updates the stats and rankings they affect.

The words used here (review, opinion, mention, aspect, ranking) are defined in [domain-model.md](domain-model.md). Each bolt's build plan, its deferred work and its check results are under `docs/bolt/` and `docs/reports/`: bolt F01 built the system ([build-plan.md](bolt/F01/build-plan.md), [backlog.md](bolt/F01/backlog.md), [F01-checks.md](reports/F01-checks.md)), and bolt F02 changed the ranking to a Bayesian average ([build-plan.md](bolt/F02/build-plan.md), [backlog.md](bolt/F02/backlog.md), [F02-checks.md](reports/F02-checks.md)).

## Stack (decided 2026-12-06)

| Part | Choice |
|---|---|
| Pipeline | Python |
| Punctuation (stage 02) | punctuator2's pretrained model, weights converted to `.npz`, forward pass rewritten in numpy |
| Aspect extraction (stage 03) | the Java jar's rules ported to Python, on Stanza's dependency parser |
| Sentiment (stage 03) | NLTK VADER, as in the base project |
| Ranking (stage 05) | Bayesian average per hotel and aspect (decided 2026-12-11, bolt F02; the plain average from 2026-12-07 led 139 of 147 large rankings with a single review) |
| Schema migrations | Flyway, plain SQL files |
| API | Java, Spring Boot |
| UI | Vue.js, plain JavaScript (no TypeScript); reference design in [ui-reference/index.html](bolt/F01/ui-reference/index.html), design system in [DESIGN.md](../DESIGN.md) |
| Map | Leaflet (open source), OpenStreetMap tiles |
| Database | PostgreSQL |
| Runtime | Docker, one `docker compose up` for everything |
| Data | The base project's 5,891-row sample (`Hotel_Reviews_Sample.csv`), not the full Kaggle dataset |

Exact versions are pinned where each part is built: `docker-compose.yml` (Postgres 16, Flyway 13.13.0), `pipeline/Dockerfile` and `pipeline/requirements.txt` (Python 3.12, torch 2.15.0, Stanza 1.15.1), `api/pom.xml` (Spring Boot 4.2.0, Java 21) and `web/Dockerfile` (Node 24, nginx 1.29).

Why each choice, and what it replaces:

- Punctuation: [punctuator2-security.md](research/punctuator2-security.md). The original code loads models with pickle on an abandoned runtime, so we keep the model and rewrite the code around it.
- Aspect extraction: [aspect-extractor.md](research/aspect-extractor.md). It documents the Java jar and how each of its rules maps to Python.
- Ranking: [ranking.md](research/ranking.md). It compares the base project's formula, plain average and Bayesian average.

## Shape

```
docker compose (project name: absa-hotel-engine)
  db        postgres            volume: db-data
  migrate   flyway              applies db/migrations, then exits
  pipeline  python              run on demand: ingest, rebuild or estimate-m, then exit starts after migrate
  api       spring boot         reads db, serves /api/*        port 8080                starts after migrate
  web       vue (built) + nginx serves the UI, proxies /api    port 80
```

The repo's folder layout is in [AGENTS.md](../AGENTS.md).

## How a batch flows through

The first load and every later update go through the same code: the sample CSV is simply batch 1.

```
pipeline ingest data/raw/Hotel_Reviews_Sample.csv       first load
pipeline ingest data/incoming/2026-12-10.csv            any later batch
```

1. **s01 fit dataset** registers the file in `ingest_batches` and records its SHA-256, so the same file can't load twice.
   - It splits each row into a praise review and a complaint review, as notebook 01 did, but keeps which half each came from as `polarity_label`. Empty halves (`No Negative`, `No Positive`, blank) are skipped here and never stored. The base project removed them by hand.
   - Each review gets a `content_hash`: the hash of the **whole source row plus which half** it came from. Review text alone isn't enough, because short reviews repeat ("Nothing" appears 262 times in the sample), and a text-only hash would merge 790 different reviews. A review that's already stored is skipped, so a batch that overlaps an earlier one does no harm. Exact duplicate rows in a source file are stored once.
   - A hotel not seen before gets a new `hotels` row, using the `lat`/`lng` from the row. If the row has none, s01 uses `data/raw/Adjusted_Hotel_Info.csv`, the hand-fixed coordinates from the base project. 30 rows in the sample need it.
   - A city not seen before gets a new `cities` row. A city's coordinates are the average of its hotels' coordinates, recomputed whenever s01 adds hotels to it.
2. **s02 clean reviews** restores the apostrophes the base project's notebook 02 restored, then punctuates the text with the local model.
3. **s03 aspect sentiment** runs the ported extractor on each new review, producing `(opinion, aspect)` pairs. VADER scores each opinion. **When an aspect isn't already in `aspects`, it's inserted then**, so the vocabulary grows from what the extractor finds. Nothing is typed in by hand.
4. **s04 build database** adds the new reviews' scores into `hotel_aspect_stats` as increments (`pos_sum = pos_sum + new`), and the same for `aspects.mention_count`. It also adds each mention's score squared into `score_sq_sum`, which only `estimate-m` reads. It records every `(city, aspect)` pair it touched.
5. **s05 rank** ranks hotels by their **Bayesian average** for the aspect: `(pos_sum + neg_sum + m × C) / (mentions + m)`.
   - C is the pair's typical score: the city's mention scores for the aspect divided by its mentions. A pair with fewer than 30 mentions borrows C from the aspect across all cities. s05 stores each pair's C in `pair_priors`, in the same transaction as the ranking.
   - m is the one stored in `ranking_params`. An ingest never changes it; only `pipeline estimate-m` does (below). The first ingest into an empty database estimates it once, before s05.
   - It recomputes `recommendations` only for the touched `(city, aspect)` pairs, plus every pair of a touched aspect that borrows the all-cities C, because that C just moved.
   - Each pair's rows are replaced in one transaction, so the API never sees a half-written ranking.
   - A hotel's score depends only on its own reviews, but its rank depends on every other hotel in the pair, so the whole pair is re-ranked.
   - Ties are broken by hotel name, then id. Names are unique within a city, so the order doesn't depend on the order hotels were first loaded in, and an incremental load ranks exactly like a full one.
   - Scores are exact `numeric`: VADER rounds each opinion score to 4 decimals, so sums never drift.
   - The formula and its SQL are in [ranking.md](research/ranking.md), section 3.

Each review row has a `stage` column (1 to 5) recording the last stage it finished. Each stage picks up only the reviews the previous stage finished, so a batch that dies halfway resumes from where it stopped on the next run. Reviews join on `review_id` throughout, never on row order. In the base project, joining by position and pandas index is how files from different runs got mixed together. [base-project-notebooks.md](research/base-project-notebooks.md) lists what each original notebook read and wrote.

| Stage | Base project source | Reads | Writes |
|---|---|---|---|
| s01 fit dataset | `01 Fitting Dataset` | batch CSV | `ingest_batches`, `cities` and `hotels` (new only), `reviews` |
| s02 clean reviews | `02 Clean Reviews` | `reviews` at stage 1 | `reviews.clean_text` |
| s03 aspect sentiment | the Java jar + `03 Aspect Based Sentiment` | `reviews` at stage 2 | `aspects` (new only), `review_aspects` |
| s04 build database | `04 Build Database` | `review_aspects` of reviews at stage 3 | `hotel_aspect_stats`, `aspects.mention_count` |
| s05 rank | `05 Web Integration` + `Library/normalize.py` (formula replaced by the Bayesian average) | `hotel_aspect_stats` for touched pairs, `ranking_params` | `recommendations`, `pair_priors` |

### Estimating m

```
pipeline estimate-m           estimate m from the current stats, store it, then re-rank every pair
```

m is how many imaginary mentions at C every hotel starts with, so a hotel with one review stays close to C. For each aspect with at least 200 mentions, `estimate-m` divides how much one hotel's reviews disagree (noise) by how much hotels really differ (signal), as [ranking.md](research/ranking.md) section 3 describes. One m serves every aspect: the median of those estimates, rounded to 2 decimals, or 10 when no aspect qualifies. The arithmetic is exact decimal, so the same stats always give the same m. It runs by hand, takes the run lock and is recorded in `pipeline_runs` as `estimate-m`. On the sample it gives 12.40, the median of 9 aspects.

## One run at a time

Two runs at the same time would both add to the same sums and double-count. So every `ingest`, `rebuild` and `estimate-m` starts the same way:

1. It takes a Postgres advisory lock with `SELECT pg_try_advisory_lock(<fixed key>)` on its own connection, held until the run ends.
2. If that returns `false`, another run is in progress. The run prints which one, from `pipeline_runs`, and exits with an error, without touching any data.
3. If it gets the lock, it first marks any `pipeline_runs` row still showing `running` as `failed`. Holding the lock proves nothing else is running, so such a row was left by a run that crashed. Then it inserts its own row and starts.

The lock belongs to the database session, so it's released when the run's connection closes, whether the run finishes or crashes ([tested](reports/F01-checks.md#design-phase-checks-postgres-16)).

## Rebuilding after a scoring change

**New reviews never trigger a rebuild.** Ingest updates only the hotels and lists the new reviews touch. A rebuild runs only when someone starts it by hand, after changing the code that scores reviews.

Ingesting only adds. When the code that produces scores changes, every stored score is stale, and adding can't fix that. Examples: the extractor rules, the VADER word list, or the zero-score fixes in [backlog.md](bolt/F01/backlog.md). A rebuild recomputes them from the reviews already stored.

```
pipeline rebuild               re-run s03 to s05 over every review (extractor or sentiment changed)
pipeline rebuild --from s02    also re-punctuate first (punctuator changed)
pipeline rebuild --from s04    keep the stored opinions, recompute only stats and rankings (ranking changed)
```

`--from s04` copies `aspects` (with `mention_count` reset to 0) and `review_aspects` into staging unchanged, so nothing is parsed again. On the sample it takes about 10 seconds, against about 2.5 hours for a rebuild that parses every review. It refuses to run while any review is below stage 3, because it would skip that review's opinions.

1. It takes the run lock above, so no ingest can start while it runs.
2. It creates empty staging copies of the tables it will rewrite: `aspects_next`, `review_aspects_next`, `hotel_aspect_stats_next`, `recommendations_next` and `pair_priors_next`, each made with `CREATE TABLE ... (LIKE ... INCLUDING ALL)`.
3. It runs s03 (or, with `--from s04`, copies the stored opinions) to s05 over **every** stored review, whatever its `stage`, writing only into the staging tables. The API keeps serving the old data the whole time.
4. In one transaction it empties the live tables (`TRUNCATE`), copies the staging rows in with their ids, and resets each id sequence to the new maximum. The API sees either all old or all new data, never a mix. Then the staging tables are dropped.
5. It records the run in `pipeline_runs`, with the git commit it ran from, so you can tell which code produced the live data.

The swap copies rows instead of renaming the staging tables, because `LIKE` doesn't copy foreign keys. Renaming would quietly drop the constraints Flyway created ([tested](reports/F01-checks.md#design-phase-checks-postgres-16)).

With `--from s02`, the new punctuation is written to `reviews.clean_text` in place, before step 3. During that window the best-reviews text can change before the scores do. That's harmless for a local project, and it isn't worth a second copy of `reviews`.

## Schema and migrations

Flyway owns the schema. Nothing else creates or changes tables.

- Each schema change is a numbered SQL file in `db/migrations/`: `V1__init.sql`, then `V2__add_cities.sql`, and so on. This is Flyway's versioned-migration naming, from its docs.
- A `migrate` service in Compose runs the `flyway/flyway` image against the database and exits. `pipeline` and `api` start only after it finishes successfully (Compose `depends_on` with `service_completed_successfully`).
- An applied migration is never edited. A change means a new file.
- The pipeline never creates live tables. The only tables it makes are a rebuild's temporary staging copies, built with `LIKE` so their columns always match the migrated schema.
- Spring Boot's own schema generation is off (`spring.jpa.hibernate.ddl-auto=validate`). The API fails at startup if its entities don't match the tables, instead of quietly altering them.

## Database

The tables as `db/migrations/V1__init.sql` and `V2__bayesian_ranking.sql` create them (the files are the source of truth):

```
ingest_batches(id, source_file, file_sha256 unique, received_at, review_count)
pipeline_runs(id, kind, batch_id, started_at, finished_at, status, git_commit)   kind: ingest | rebuild | estimate-m; status: running | succeeded | failed
cities(id, name unique, lat, lng)                                    lat/lng = average of its hotels
hotels(id, name, address, city_id, avg_score, lat, lng)              unique(name, city_id)
reviews(id, batch_id, hotel_id, text, clean_text, polarity_label,          polarity_label: praise | complaint
        review_date, reviewer_score, content_hash unique, stage)        stage: 1 to 5
aspects(id, name unique, mention_count, first_batch_id)
review_aspects(id, review_id, hotel_id, aspect_id, opinion, sentiment)  index(hotel_id, aspect_id)
hotel_aspect_stats(hotel_id, aspect_id, pos_sum, neg_sum, mentions,  pk(hotel_id, aspect_id)
                   score_sq_sum)
recommendations(city_id, aspect_id, rank, hotel_id, score)           pk(city_id, aspect_id, rank), unique(city_id, aspect_id, hotel_id)
ranking_params(id, m, estimated_at, aspects_used)                    one row (id = 1): the m every ranking uses
pair_priors(city_id, aspect_id, prior, scope)                        pk(city_id, aspect_id); scope: city | all_cities
```

Ids are `GENERATED BY DEFAULT AS IDENTITY`, so a rebuild can copy rows back with their ids. Sentiments and sums are `numeric`, not floating point.

Keying hotels by `(name, city_id)` fixes the base project's collision on hotel names shared across cities. `review_aspects.hotel_id` is copied from `reviews` so the best-reviews query below can use one index.

### Best reviews come from a query, not a table

The base project stored the top 3 reviews per hotel and aspect in `best_reviews_dict`. Here they're computed when asked for, from `review_aspects` and `reviews`. A review's score for an aspect is the sum of its positive opinion scores for that aspect, the same measure notebook 03 used.

```sql
SELECT r.id, r.clean_text, s.score
FROM (
  SELECT review_id, SUM(GREATEST(sentiment, 0)) AS score
  FROM review_aspects
  WHERE hotel_id = :hotelId AND aspect_id = :aspectId
  GROUP BY review_id
  ORDER BY score DESC, review_id
  LIMIT 3
) s
JOIN reviews r ON r.id = s.review_id
ORDER BY s.score DESC, r.id;
```

New reviews show up in it straight away, with no stage to keep in sync. It only reads one hotel's mentions of one aspect, through the `(hotel_id, aspect_id)` index, so it stays small.

## API

The contract is [openapi.yaml](openapi.yaml) (OpenAPI 3.0.3). Spring Boot implements it, and the Vue app builds against it; `web/mock/` serves its examples for UI work without a database. It defines four endpoints (`/api/cities`, `/api/aspects`, `/api/recommendations` and `/api/hotels/{id}`) and one error shape. This section covers only how the API computes its answers. **If it and openapi.yaml disagree, openapi.yaml wins.**

**Cities.** The UI resolves a dropped pin to the nearest city within 30 km, using these coordinates. The server isn't involved.

**Aspects.** The search view asks for aspects before any city is chosen, so `cityId` is optional. Without it, the list covers every city, and the UI uses it for autocomplete and to spot an unknown aspect before searching. With it, the counts are for that city. The empty-results state uses that for "often mentioned in this city".

**Recommendations.** These are 10 per page. Page `p` is the rows with `rank` from `(p − 1) × 10 + 1` to `p × 10`, a range read on the `recommendations` primary key. `total` is the number of ranked hotels in the city for that aspect. `cityAverage` is the pair's C from `pair_priors`, with `cityAverageScope` saying whether it came from the city or from all cities; the hotel dialog compares against the same number. The pin's lat/lng aren't sent: the UI works out each hotel's distance from the pin itself.

**Hotel detail.** This drives the hotel dialog.
- `aspect` holds the hotel's score for the searched aspect from `recommendations`, the same number the list shows, plus its plain `average` and `mentions` from `hotel_aspect_stats`, and the same `cityAverage` and `cityAverageScope`. It's null when the hotel isn't ranked for the aspect.
- `strongest` and `weakest` come from the hotel's ranked aspects with **at least 2 mentions**, ordered by their `recommendations` score. `weakest` leaves out anything already in `strongest`, so a hotel with few aspects shows each one once.
- `reviews` is the best-reviews query above.

```sql
-- strongest; weakest is the same with ASC, excluding the strongest ids
SELECT a.name AS aspect, r.score, s.mentions
FROM recommendations r
JOIN hotel_aspect_stats s ON s.hotel_id = r.hotel_id AND s.aspect_id = r.aspect_id
JOIN aspects a ON a.id = r.aspect_id
WHERE r.hotel_id = :hotelId AND s.mentions >= 2
ORDER BY r.score DESC, a.name
LIMIT 3;
```

## UI

[ui-reference/index.html](bolt/F01/ui-reference/index.html) is the reference design. The Vue build rebuilds it against the API above.

1. Name an aspect, with autocomplete.
2. Drop a pin, or click one of the city pins on the map. The pin resolves to a city.
3. Get every ranked hotel in that city: the map on the left with markers for the current page, and the ranked list on the right, 10 per page.
4. Open a hotel to see its dialog.

It needs designed empty, loading and error states, plus an unknown-aspect state; the base project had one error page and nothing else. A hotel with no coordinates appears in the list without a pin.

- **Highlighting the aspect in a review happens in the view.** The UI finds the aspect word in the review text and marks it. The database stores nothing for it.
- **Not in bolt F01.** The reference UI also shows a sentiment split and reviewer details on each review. Both are in [backlog.md](bolt/F01/backlog.md) (items 1 and 2), so the Vue build leaves them out.

## Models

The punctuator and Stanza models live in `models/`, which is git-ignored apart from `SHA256SUMS`; what each file is and how to check it is in [models/README.md](../models/README.md). The pipeline image copies them in and checks their hashes at startup, before any database connection (`pipeline/modelcheck.py`).

## Open decisions

1. **Minimum mentions for ranking (s05).** Should a hotel need a minimum number of mentions, such as 3, before it's ranked? The Bayesian average pulls a single review toward C, but a single review with several strong opinions can still lead: after bolt F02, 88 of the 147 rankings with 20 or more hotels are led by one mention ([F02-checks.md](reports/F02-checks.md)). See [ranking.md](research/ranking.md), sections 2 to 4.
2. **Extractor pass mark and quirks.** The port is measured against the base project's 43,539-line answer key ([extractor-parity.md](reports/extractor-parity.md)). What share counts as passing, and which quirks to fix, such as duplicate pairs, are still to decide. See [aspect-extractor.md](research/aspect-extractor.md).
3. **How the pipeline is triggered.** By hand (`docker compose run pipeline ingest <file>`) to start with, or a watcher on `data/incoming/`. By hand is simpler and enough for now.
