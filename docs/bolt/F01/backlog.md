---
created: 2026-12-07
type: plan
status: in-progress
tags: [absa, backlog, bolt-f01]
---

# Backlog

These were deliberately left out of bolt F01. Each one says what it is, why it matters, and what it would take. The system as built is described in [architecture.md](../../architecture.md).

## 1. Sentiment split per hotel and aspect

**What.** The reference UI's hotel dialog ([ui-reference/index.html](ui-reference/index.html)) shows a positive / neutral / negative split for the chosen aspect: how many mentions fell on each side.

**Why it's left out.** `hotel_aspect_stats` stores sums and a mention count, not counts per side. Bolt F01 shows the aspect score and mention count only.

**What it would take.**
- Add `pos_count`, `neu_count` and `neg_count` to `hotel_aspect_stats`, updated by addition in s04 like the other columns.
- A rule for "neutral". VADER's README uses ±0.05: at least +0.05 is positive, at most −0.05 is negative, anything between is neutral. That interacts with item 3, because most of today's zero scores aren't really neutral opinions.

## 2. Reviewer details on each review

**What.** The reference UI shows where each reviewer is from, the type of stay and the date.

**Why it's left out.** s01 keeps only `review_date`. The base project dropped the other columns too.

**What it would take.** Keep the Kaggle columns `Reviewer_Nationality` and `Tags` in s01, and store them on `reviews`, for example as `reviewer_nationality` and `trip_tags`. `Tags` is one string holding several tags (for example "Leisure trip" and "Couple"), so it needs parsing into a list. Then return them with the best reviews in the hotel-detail endpoint.

## 3. Fix the zero sentiment scores

**What.** In the base project's data, 70.8% of single-opinion pairs score exactly 0. Some of those words aren't opinions at all ("had", "room"). Others are hotel opinions VADER doesn't know ("small", "spacious", "quiet"). The full analysis is in [ranking.md](../../research/ranking.md), section 4.

**What it would take.** The three proposed fixes (an adjective filter, a hotel word list learned from the praise/complaint labels, and a person approving that list) are set out in [ranking.md](../../research/ranking.md), section 4, "Proposed fixes".

Changing scoring this way makes every stored score stale, so it ships with a full rebuild (architecture.md, "Rebuilding after a scoring change").

## 4. Keep junk out of the aspect list

**What.** Every aspect the extractor finds goes into `aspects` and so into autocomplete. In the base project that included "it", "i", "we" and "this", and bolt F01 keeps them too: they show in autocomplete and in the hotel dialog's strongest and weakest tables. Only the popular-aspect chips skip pronouns.

**What it would take.**
- Accept an aspect only if Stanza tags it as a noun.
- Add a small stop list for nouns that are never aspects.
- Show an aspect in autocomplete only after a minimum number of mentions.

## 5. Merge synonyms

**What.** "wifi", "wi-fi" and "internet" are stored as three aspects, so their mentions are split three ways.

**What it would take.** A reviewed synonym file that maps variants to one aspect. s03 applies it when it inserts aspects. Changing the file needs a rebuild, like item 3.
