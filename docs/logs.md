---
created: 2026-12-11
type: note
status: in-progress
tags: [absa, aidlc, bolts, changelog]
---

# Logs

The current bolt, and every change to the three system docs: [architecture.md](architecture.md), [domain-model.md](domain-model.md) and [openapi.yaml](openapi.yaml). How bolts work is in [AGENTS.md](../AGENTS.md), "How work happens".

## Current bolt

None. F02, Bayesian ranking and UI changes, was finished on 2026-12-12. The next bolt starts with a discussion.

| Bolt | Plan | Built | Finished |
|---|---|---|---|
| F02 | [build-plan.md](bolt/F02/build-plan.md) | 2026-12-11 ([checks](reports/F02-checks.md)) | 2026-12-12 |
| F01 | [build-plan.md](bolt/F01/build-plan.md) | 2026-12-07 ([checks](reports/F01-checks.md)) | 2026-12-11 |

## Changes to the system docs

Newest first. Each entry gives the date, the bolt, the doc, what changed and why.

### 2026-12-11, F02: Bayesian ranking

- **architecture.md:** the ranking row in "Stack" is now the Bayesian average. s04 also adds `score_sq_sum`; s05 gives the formula, C with its 30-mention all-cities fallback, the stored m, and the extra re-ranking of borrowing pairs. A new "Estimating m" section covers `pipeline estimate-m`. "Rebuilding" adds `--from s04`, and `pair_priors_next` joins the staging tables. "Database" lists V2's `score_sq_sum`, `ranking_params` and `pair_priors`, and the `estimate-m` run kind. "API" now reads every score from `recommendations` and `cityAverage` from `pair_priors`, with the strongest/weakest SQL to match. "UI" step 2 says "click one of the city pins on the map" (it said "city label" until the follow-up changes the same day). Open decision 1 records that 88 of 147 large rankings are still led by one mention. Why: the plain average let single reviews lead 139 of them.
- **domain-model.md:** new terms "plain average", "typical score (C)" and "m". "Hotel aspect score" is now the Bayesian average, and "City average" is now C, with the all-cities fallback. Rule 9 covers `score_sq_sum`. The API table adds `cityAverageScope` and `aspect.average`. Why: the same as above.
- **openapi.yaml:** `score` is now the Bayesian score, and the intro gives its formula. `cityAverage` is now C, the typical score hotels are pulled toward. A new `cityAverageScope` (`city` or `allCities`, null with `cityAverage`) is required on the recommendations page and on the hotel's `aspect`. The hotel's `aspect` also gains `average`, the plain average before the pull, and is null when the hotel isn't ranked for the aspect. Examples updated. Why: with the plain average, 139 of the 147 rankings with 20 or more hotels were led by a single mention ([build-plan.md](bolt/F02/build-plan.md), "Why the ranking changes").

### 2026-12-11, F01

- **Log started.** Changes from before this date were written up from the uncommitted diff against `d140e89`.

### 2026-12-10, F01: docs brought in line with the finished build

- **architecture.md, domain-model.md, openapi.yaml:** moved from `docs/bolt/F01/` to `docs/`, because they describe the system as it stands rather than one bolt. `openapi.yaml`'s content is unchanged.
- **architecture.md:**
  - "Database" now matches `db/migrations/V1__init.sql`: the allowed `status` and `polarity_label` values, `stage` 1 to 5, `UNIQUE (city_id, aspect_id, hotel_id)` on `recommendations`, `BY DEFAULT` identity ids, and `numeric` scores. It was marked "first draft".
  - s05 now states its tie-break, hotel name then id, and that scores are exact `numeric`.
  - The strongest/weakest SQL breaks ties by aspect name, as the API does.
  - "API" no longer restates the endpoints; it points at `openapi.yaml` and keeps only how answers are computed.
  - "Stack" lists the pinned versions instead of "I'll pick exact versions when building".
  - "Models" points at `models/README.md`. The folder tree was replaced by a link to `AGENTS.md`.
  - Open decision 1 says "minimum mentions" (the filter runs on mentions). Open decision 2 now covers the extractor's pass mark as well as its quirks.
  - Reviews are "praise" and "complaint", the domain model's words.
  - Dated test results moved to [F01-checks.md](reports/F01-checks.md).
- **domain-model.md:** status set to complete.

### 2026-12-10, F01: naming

- **architecture.md, domain-model.md:** "3162" became "the base project". The GitHub link stays.

### 2026-12-07, F01: during the build

- **architecture.md:** "Shape" gained the compose project name `absa-hotel-engine` and the volume `db-data`. The names keep clear of an older attempt's leftover Docker volume.
