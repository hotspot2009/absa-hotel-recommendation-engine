# absa-hotel-recommendation-engine

Aspect-based hotel search. Pick a city and an aspect you care about (room, staff, breakfast) and get hotels ranked by how reviewers talked about it, on a map, with the reviews behind each ranking.

A Python pipeline turns raw reviews into rankings in PostgreSQL. A Spring Boot API and a Vue app with a Leaflet map read them. Everything runs in Docker.

This is a rebuild of a 2019 prototype, [hotspot2009/3162](https://github.com/hotspot2009/3162), which these docs call the base project.

## Who it's for

- A traveller choosing a hotel in a city who cares most about one thing, such as the room, the staff or the breakfast. They want hotels ranked by what reviewers said about that thing, not by one overall star score.

## How it works

1. Name an aspect: type it, or pick one of the popular ones.
2. Drop a pin on the map, or pick a city. The app works out the city from the pin, and the results cover the whole city.
3. Hotels come back ranked by a Bayesian average of their review sentiment for that aspect, which keeps a hotel with only one or two reviews close to the city's typical score, 10 per page, with markers on the map for the current page. A hotel with no coordinates is still listed, just without a marker.
4. Open a hotel to see its score against the city average, how many reviews mention the aspect, its strongest and weakest aspects (each with at least 2 mentions), and its best reviews with the aspect highlighted.

The rankings come from aspect extraction: the pipeline finds `(opinion, aspect)` pairs in each review and scores each opinion's sentiment. A sentiment split and reviewer details are deferred ([backlog](docs/bolt/F01/backlog.md), items 1 and 2).

## Principles

- **The aspect is the unit.** Every screen answers "how good is this hotel at the thing I asked about?"
- **Show the evidence.** A score always sits next to the reviews and counts behind it.
- **Be honest about thin data.** Many hotels have only one mention of an aspect, and the UI says so instead of hiding it.
- **Invent nothing.** No testimonials, user counts or claims exist, and none get made up. Filler data, as in the reference UI, is labelled as filler.

## Run it

You need Docker, the review data in `data/raw/` (see [data/README.md](data/README.md)) and the models in `models/` (see [models/README.md](models/README.md)).

```
docker compose up -d                                                      # db, migrate, api, web
docker compose run --rm pipeline ingest data/raw/Hotel_Reviews_Sample.csv
```

Then open http://localhost. The ingest parses every review with Stanza on the CPU, which is slow: on a 4-core laptop, expect about an hour for the full sample. That's an estimate from a partial run; the measurements are in [docs/reports/performance.md](docs/reports/performance.md). A later batch in the same column layout goes in `data/incoming/` and is ingested the same way, with the stack running. After changing how reviews are scored, `docker compose run --rm pipeline rebuild` recomputes every score.

`tools/split_sample_by_date.py` splits the sample into two batches by review date, for trying an incremental load.

## Develop and test

Build, test and report commands, the repo's rules, and the gotchas measured during the build are in [AGENTS.md](AGENTS.md). Coding agents read it too.

## Docs

The architecture, domain model and API contract describe the system as it stands. Work is planned in bolts, short build cycles, each with its own folder under `docs/bolt/`; [docs/logs.md](docs/logs.md) records the current one and every change to the system docs. Studies of the base project are in `docs/research/`, and the results of running things (the build checks, the parity and agreement reports, performance) are in `docs/reports/`.

System, shared by every bolt:

- [Architecture](docs/architecture.md): stack, pipeline stages, schema, API, open decisions
- [Domain model](docs/domain-model.md): what a review, opinion, mention, aspect and ranking mean, and the rules between them
- [API contract](docs/openapi.yaml): OpenAPI 3.0.3 spec the Spring Boot API implements and the Vue app builds against
- [Design system](DESIGN.md): colours, type, layout and components for the UI
- [Logs](docs/logs.md): the current bolt, and every change to the architecture, domain model and API contract

Bolt F01 ([docs/bolt/F01/](docs/bolt/F01)):

- [Build plan](docs/bolt/F01/build-plan.md): the order to build in, and the check that proves each step is done
- [Backlog](docs/bolt/F01/backlog.md): work deliberately left out of this bolt
- [Reference UI](docs/bolt/F01/ui-reference/index.html): the static design the Vue app was built from

Bolt F02 ([docs/bolt/F02/](docs/bolt/F02)), Bayesian ranking and UI changes:

- [Build plan](docs/bolt/F02/build-plan.md): the steps and their checks, waiting for "build"
- [Backlog](docs/bolt/F02/backlog.md): work deliberately left out of this bolt

Research ([docs/research/](docs/research)):

- [Base project notebooks](docs/research/base-project-notebooks.md): what each original notebook read and wrote
- [Base project study](docs/research/base-project-study.md): how the prototype worked and what was wrong with it
- [Aspect extractor](docs/research/aspect-extractor.md): the original Java extractor's rules, and the Python port plan
- [punctuator2 security review](docs/research/punctuator2-security.md): risks in the punctuation model and how we use it safely
- [Ranking](docs/research/ranking.md): how stage s05 ranks hotels per aspect, three formulas compared with code

Reports ([docs/reports/](docs/reports/)):

- [F01 checks](docs/reports/F01-checks.md): what every build-plan check returned
- [Extractor parity](docs/reports/extractor-parity.md) and [punctuation agreement](docs/reports/punctuation-agreement.md): how closely the ported extractor and the local punctuator match the base project
- [Performance](docs/reports/performance.md): speed and memory measured on a 4-core laptop
- [Model setup](docs/reports/model-setup.md): how the model files were fetched, checked and converted
