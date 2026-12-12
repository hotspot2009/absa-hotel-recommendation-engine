---
created: 2026-12-11
type: plan
status: draft
tags: [absa, backlog, bolt-f02]
---

# Backlog

These were deliberately left out of bolt F02 ([build-plan.md](build-plan.md)). F01's open items are in [F01's backlog](../F01/backlog.md).

## 1. One m per aspect

**What.** F02 uses one m for every aspect, the median of the per-aspect estimates.

**Why it's left out.** On the 2026-12-11 data the estimates run from 4.4 (breakfast) to 68.1 (bed), and they fail for 5 of the 14 aspects with 200 or more mentions. At these sample sizes the spread is mostly noise.

**What it would take.** A column for an aspect's own m in a table keyed by aspect, used only when that aspect's estimate is stable from one `estimate-m` run to the next. Revisit once the data has grown well past the sample.

## 2. Sentences joined across a missing full stop

**What.** "Cleanliness and neatly appointed room Very efficient and friendly staff" became one sentence, so "very efficient" and "friendly" were scored as opinions about the room. That put Dorset Square Hotel first for London rooms.

**Why it's left out.** It hasn't been measured. Nobody knows yet how many opinions are attached to the wrong aspect this way. Which extractor quirks to fix is also an open decision (architecture.md, open decision 2).

**What it would take.** First, count the reviews where a capitalised word follows a lowercase word with no punctuation between them. If that count is large, split the sentence there in s02, then run a full `rebuild --from s02`.

## 3. When `estimate-m` runs

**What.** F02 runs `estimate-m` by hand.

**Why it's left out.** It depends on how the pipeline is triggered (architecture.md, open decision 3).

**What it would take.** Run it after every N ingests, or on a schedule, once the trigger is decided.

## 4. Aspects with one mention in the whole dataset aren't pulled

**What.** 2,396 aspects have exactly one mention across all cities, such as "shower choice". A pair that thin borrows C from the aspect across all cities, but that C is the one mention's own score, so the Bayesian score equals it. All 42 scores past ±1 after F02 are of this kind ([F02-checks.md](../../reports/F02-checks.md)).

**Why it's left out.** It only touches rare aspects nobody is likely to search for, and the fix is a choice about what C should be.

**What it would take.** Below some number of mentions for the aspect as a whole, fall back once more, to the typical score across all aspects. That's ranking.md's third candidate prior ("London, all aspects"), applied as a last resort. It would mean another scope value in `pair_priors`.

## 5. Single reviews still lead 88 of 147 large rankings

**What.** The Bayesian average cut the rankings led by one mention from 139 to 88 of the 147 with 20 or more hotels. A single review whose opinions add up to well past 1 still beats hotels with several ordinary reviews.

**Why it's left out.** The direct fix is a minimum number of mentions, which is Niaz's open decision (architecture.md, open decision 1).

**What it would take.** A one-line filter in s05 (`MIN_MENTIONS`), then `pipeline rebuild --from s04`. Or a larger m, which pulls every hotel harder, at the cost of the per-aspect estimate.
