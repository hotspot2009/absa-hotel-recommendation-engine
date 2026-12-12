# AGENTS.md

Instructions for coding agents working in this repo. Humans start at [README.md](README.md).

Aspect-based hotel search: a Python pipeline turns hotel reviews into per-aspect rankings in PostgreSQL, a Spring Boot API reads them, and a Vue app shows them on a Leaflet map. Everything runs in Docker. It rebuilds a 2019 prototype, [hotspot2009/3162](https://github.com/hotspot2009/3162); every doc calls it **the base project**, and so should you.

## How work happens: AI-DLC, in bolts

Niaz works with the AI-Driven Development Lifecycle (AI-DLC). Work comes in bolts, short build cycles. Each bolt gets a folder, `docs/bolt/F01/`, then `F02/`, and so on. **The current bolt is recorded in [docs/logs.md](docs/logs.md)**, and only there.

1. **Discuss.** A bolt starts as a conversation with Niaz about what it should deliver. Ask, propose and push back. Write no code yet.
2. **Plan.** The discussion ends in `docs/bolt/Fnn/build-plan.md`: every step, each with a check you can run that proves it's done (F01's [build-plan.md](docs/bolt/F01/build-plan.md) shows the format). Anything deliberately left out goes in that bolt's `backlog.md`. When a new bolt starts, set it as the current bolt in `docs/logs.md`.
3. **Build.** Nothing in the plan runs until Niaz says **"build"**. Then work through the plan in order. A step is done when its check passes and you've read the output. Record the results in `docs/reports/Fnn-checks.md`.
4. **Log.** Any change to [docs/architecture.md](docs/architecture.md), [docs/domain-model.md](docs/domain-model.md) or [docs/openapi.yaml](docs/openapi.yaml) gets an entry in `docs/logs.md`, in the same change: the date, the bolt, the doc, what changed and why. These three docs describe the system as it stands, so they sit outside the bolt folders and every bolt updates them.
5. **Finish.** When Niaz says the bolt is finished, mark it finished in `docs/logs.md` and clear the current bolt. After that, the finished bolt's folder isn't edited.

## Where things are

```
docker-compose.yml        db, migrate (Flyway), api, web; pipeline runs on demand (profile "pipeline")
db/migrations/            V1__init.sql and later; Flyway owns the schema
pipeline/                 Python: stages/ s01-s05, punctuate/ (numpy port), extract/ (Stanza + ported rules), tests/
api/                      Spring Boot 4.2, Java 21
web/                      Vue 3, plain JavaScript, Vite; mock/ is a mock API from openapi.yaml's examples
tools/                    one-off scripts (convert the punctuator model, split the sample by date)
data/                     review data and the base project's answer key, git-ignored (data/README.md)
models/                   punctuator and Stanza models, git-ignored; only SHA256SUMS and README are tracked
docs/architecture.md      the system as it stands, shared by every bolt: stack, stages, schema, API, open decisions
docs/domain-model.md      the terms and the rules between them, shared by every bolt
docs/openapi.yaml         the API contract, shared by every bolt; the API tests validate against it
docs/logs.md              the current bolt, and every change to the three docs above
docs/bolt/Fnn/            one folder per bolt: its build plan and deferred work (F01 also holds the reference UI)
docs/research/            studies of the base project and its tools, and the ranking comparison
docs/reports/             results of running things: build-plan checks, parity, punctuation agreement, performance, model setup
DESIGN.md                 design system (read by the impeccable design skill)
README.md                 for people: who it's for, how it works, its principles, how to run it
```

## Which doc wins

1. [docs/openapi.yaml](docs/openapi.yaml) is the API contract. It wins over [architecture.md](docs/architecture.md) if they disagree.
2. The current bolt's `build-plan.md` gives the runnable check for every step. A step is done when its check passes and the output has been read.
3. [docs/domain-model.md](docs/domain-model.md) defines review, opinion, mention, aspect and ranking. Use those words with those meanings.
4. [DESIGN.md](DESIGN.md) governs the UI. [docs/research/](docs/research/) explains why things are the way they are; it doesn't set rules.

## Rules that always hold

- **Flyway owns the schema.** Change it with a new `V2__...sql`. Never edit an applied migration, not even a comment: Flyway checksums the whole file, and `migrate` then fails on every existing database.
- **Only the pipeline writes data.** The API is read-only and runs with `spring.jpa.hibernate.ddl-auto=validate`, so an entity that doesn't match its table stops startup.
- **Scores are exact `numeric`.** VADER rounds to 4 decimals, so sums are exact and an incremental load ranks exactly like a full one. Ranking ties break by hotel name, then id ([ranking.md](docs/research/ranking.md), section 2).
- **One pipeline run at a time**, enforced by a Postgres advisory lock. A killed run is marked failed by the next one, and rerunning the same `ingest` resumes its batch.
- **`data/` and `models/` are never committed.** Model files are checked against `models/SHA256SUMS` at startup, and a mismatch stops the run.
- **Never load the base project's pickles.** They can run code. Nothing in this repo needs them.
- **Decisions that belong to Niaz stay open** until he makes them: a minimum number of mentions before a hotel is ranked, the extractor's pass mark and which of its quirks to fix, and how the pipeline is triggered. Build without them; don't pick.
- **UI work follows DESIGN.md.** Lime marks only the searched aspect and the current selection. Lava marks what you can press. Sentiment is blue (positive) and crimson (negative). Every number uses tabular figures. Every control gets a visible 3px focus ring.

## Build and test

Run everything from the repo root. On Windows with Git Bash, prefix `docker run -v` commands with `MSYS_NO_PATHCONV=1` and mount `$(pwd -W)`, or Git Bash rewrites the paths.

| Part | Command |
|---|---|
| Stack | `docker compose up -d`, then `docker compose run --rm pipeline ingest data/raw/Hotel_Reviews_Sample.csv` |
| After a ranking change | `docker compose run --rm pipeline rebuild --from s04` (about 10 seconds, nothing re-parsed), then `docker compose run --rm pipeline estimate-m` to re-estimate m and re-rank |
| Pipeline dev image | `docker build -f pipeline/Dockerfile --target dev -t absa-pipeline:dev .` |
| Pipeline unit tests | `docker run --rm -v "$PWD:/app" -w /app absa-pipeline:dev python -m pytest -q pipeline/tests` |
| Pipeline database tests | the same on `--network absa-hotel-engine_default` with `PGHOST=db PGUSER=absa PGPASSWORD=absa PGDATABASE=absa_test`. Create and migrate `absa_test` first: `docker compose exec db psql -U absa -c "CREATE DATABASE absa_test"`, then `docker compose run --rm -e FLYWAY_URL=jdbc:postgresql://db:5432/absa_test migrate` |
| A6-A10 without re-parsing | add `-e ABSA_SEED_DB=absa` after a real ingest into `absa`: the tests replay that run's punctuation and extractor output |
| API tests | create database `absa_api_test`, then `docker run --rm --network absa-hotel-engine_default -v absa-m2:/root/.m2 -v "$PWD:/work" -w /work/api maven:3.9-eclipse-temurin-21 mvn verify`. The tests migrate the database from `db/migrations` themselves. |
| Live contract check | with the stack running: the same Maven container with `-e LIVE_API_URL=http://api:8080` and `mvn test -Dtest=LiveContractCheck -Dsurefire.failIfNoSpecifiedTests=false` |
| Web against the mock | `cd web && npm install && npm run mock`, then `node node_modules/vite/bin/vite.js --mode mock` |
| Web against the real API | `cd web && node node_modules/vite/bin/vite.js` (proxies `/api` to http://localhost:8080) |
| Extractor parity report | `python -m pipeline.extract.parity data/base-project/raw_review_input_file.txt data/base-project/java_output.txt --limit 1000 --out docs/reports/extractor-parity.md` in the dev image |
| Punctuation agreement report | `python -m pipeline.punctuate.agreement data/raw/Hotel_Reviews_Sample.csv data/base-project/raw_review_input_file.txt --out docs/reports/punctuation-agreement.md` |

## Gotchas

The measurements behind the first four are in [docs/reports/performance.md](docs/reports/performance.md). What each build-plan check returned is in [docs/reports/F01-checks.md](docs/reports/F01-checks.md).

- **Stanza is slow on a CPU**, and more threads or processes don't speed it up. Use the parity report's `--limit` instead of the full answer key, and run a full ingest in the background.
- **Keep Stanza's parser at `depparse_batch_size=1000, depparse_min_length_to_batch_separately=60`** (set in `pipeline/extract/extractor.py`). At its defaults, one chunk of reviews ran the Docker VM out of memory.
- **Keep `OPENBLAS_NUM_THREADS=1`** for the punctuator (set in the image). OpenBLAS's own threads make it many times slower on its small matrices.
- **The system Python 3.10 has a broken numpy and pandas.** Run anything that needs them in a container.
- **NLTK 3.10 refuses world-writable download folders.** The image downloads the VADER lexicon to `/usr/local/share/nltk_data` and pins its hash.
- **The API takes over a minute to start**, and nginx returns 502 until it's up.
- **On Windows, run Vite through `node node_modules/vite/bin/vite.js`.** Launchers can't run the `npx` shim.
- **Leaflet 1.9 markers with `keyboard: true` take focus but ignore Enter.** The city pins add their own keydown handler; any new keyboard-operable marker needs one too.
- **Run `rebuild --from s04` before the first `estimate-m` after migrating to V2.** V2 adds `score_sq_sum` as 0, so an estimate taken before the rebuild has no noise to measure and falls back to m = 10.
- **A hot reload can leave the Vue results view stuck on "Loading"**: reload the page before trusting a state check.
- **Spring Boot 4 moved its test modules.** `@AutoConfigureMockMvc` is in `org.springframework.boot.webmvc.test.autoconfigure`. JsonPath reads long decimals as `BigDecimal`, so compare scores with a tolerance matcher. The OpenAPI validator adds `additionalProperties: false` to each `allOf` part, so that one check is switched off in the tests.
- **An older attempt left Docker leftovers**: containers `hotel-*` and volume `absa-hotel-recommendation-engine_pgdata`. The compose project here is named `absa-hotel-engine` so it never touches them. Leave them alone unless Niaz says otherwise.
