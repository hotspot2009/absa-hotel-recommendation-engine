---
created: 2026-12-11
type: note
status: in-progress
tags: [absa, aidlc, bolts, changelog]
---

# Logs

The current bolt, and every change to the three system docs: [architecture.md](architecture.md), [domain-model.md](domain-model.md) and [openapi.yaml](openapi.yaml). How bolts work is in [AGENTS.md](../AGENTS.md), "How work happens".

## Current bolt

**None.** F01 finished on 2026-12-11. The next bolt, F02, starts with a discussion and gets its folder, `bolt/F02/`, when its build plan is written.

| Bolt | Plan | Built | Finished |
|---|---|---|---|
| F01 | [build-plan.md](bolt/F01/build-plan.md) | 2026-12-07 ([checks](reports/F01-checks.md)) | 2026-12-11 |

## Changes to the system docs

Newest first. Each entry gives the date, the bolt, the doc, what changed and why.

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
