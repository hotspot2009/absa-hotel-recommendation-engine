---
created: 2026-12-07
type: plan
status: draft
tags: [absa, backlog, further-improvements]
---

# Further improvements

These were deliberately left out of the first build. Each one says what it is, why it matters, and what it would take. The first build is described in [architecture.md](architecture.md).

## 1. Sentiment split per hotel and aspect

**What.** The reference UI's hotel dialog ([ui-reference/index.html](ui-reference/index.html)) shows a positive / neutral / negative split for the chosen aspect: how many mentions fell on each side.

**Why it's left out.** `hotel_aspect_stats` stores sums and a mention count, not counts per side. The first build shows the aspect score and mention count only.

**What it would take.**
- Add `pos_count`, `neu_count` and `neg_count` to `hotel_aspect_stats`, updated by addition in s04 like the other columns.
- A rule for "neutral". VADER's README uses ±0.05: at least +0.05 is positive, at most −0.05 is negative, anything between is neutral. That interacts with item 3, because most of today's zero scores aren't really neutral opinions.

## 2. Reviewer details on each review

**What.** The reference UI shows where each reviewer is from, the type of stay and the date.

**Why it's left out.** s01 keeps only `review_date`. 3162 dropped the other columns too.

**What it would take.** Keep the Kaggle columns `Reviewer_Nationality` and `Tags` in s01, and store them on `reviews`, for example as `reviewer_nationality` and `trip_tags`. `Tags` is one string holding several tags (for example "Leisure trip" and "Couple"), so it needs parsing into a list. Then return them with the best reviews in the hotel-detail endpoint.

## 3. Fix the zero sentiment scores

**What.** In 3162's data, 70.8% of single-opinion pairs score exactly 0. Some of those words aren't opinions at all ("had", "room"). Others are hotel opinions VADER doesn't know ("small", "spacious", "quiet"). The full analysis is in [ranking.md](ranking.md), section 4.

**What it would take.** These are the proposed fixes, in order:
1. In s03, keep a pair only if its opinion word is an adjective, using Stanza's part-of-speech tag. Rule 4 (passive verb + adverb) keeps its adverb.
2. Learn a hotel word list from the Kaggle praise/complaint labels:
   - adjectives that lean strongly one way go into VADER's `lexicon` dict with a strength;
   - balanced ones are marked descriptive and not counted.
3. A person approves that list. It's stored in the repo as `hotel_lexicon.csv` and loaded by s03.

Changing scoring this way makes every stored score stale, so it ships with a full rebuild (architecture.md, "Rebuilding after a scoring change").

## 4. Keep junk out of the aspect list

**What.** Every aspect the extractor finds goes into `aspects` and so into autocomplete. In 3162 that included "it", "i", "we" and "this".

**What it would take.**
- Accept an aspect only if Stanza tags it as a noun.
- Add a small stop list for nouns that are never aspects.
- Show an aspect in autocomplete only after a minimum number of mentions.

## 5. Merge synonyms

**What.** "wifi", "wi-fi" and "internet" are stored as three aspects, so their mentions are split three ways.

**What it would take.** A reviewed synonym file that maps variants to one aspect. s03 applies it when it inserts aspects. Changing the file needs a rebuild, like item 3.
