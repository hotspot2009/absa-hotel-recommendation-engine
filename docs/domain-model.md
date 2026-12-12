---
created: 2026-12-07
type: reference
status: complete
tags: [absa, domain-model, glossary]
---

# Domain model

This defines the things the system talks about and the rules that always hold between them. The Python pipeline, the Spring Boot entities and the Vue app should all use these words with these meanings. Tables and columns are in [architecture.md](architecture.md); this doc doesn't repeat them.

## The entities

```
City          1 ── many  Hotel
Hotel         1 ── many  Review
Ingest batch  1 ── many  Review
Review        1 ── many  Opinion
Aspect        1 ── many  Opinion

Hotel × Aspect  ->  Hotel aspect stats   (derived from opinions)
City × Aspect   ->  Ranking              (derived from hotel aspect stats)
```

Read `City 1 ── many Hotel` as "one city has many hotels, and each hotel has exactly one city".

| Entity | What it is | Identity | Table |
|---|---|---|---|
| **City** | A place hotels are grouped by: one of the six cities in the data, or a new one a batch brings. Its centre is the average position of its hotels. | name | `cities` |
| **Hotel** | A hotel in one city. | name + city | `hotels` |
| **Ingest batch** | One file of reviews loaded into the system. | the file's SHA-256 | `ingest_batches` |
| **Review** | **One half of a Kaggle row**, either the praise half (`Positive_Review`) or the complaint half (`Negative_Review`). One Kaggle row becomes up to two reviews. | content hash (whole source row + which half) | `reviews` |
| **Opinion** | One opinion phrase about one aspect, found in a review by the extractor, with a sentiment score. "very comfortable" about "bed" is one opinion. | its own id | `review_aspects` |
| **Aspect** | A thing reviewers talk about: "room", "staff", "breakfast". It's a term in the vocabulary, not a single use of the word. | name | `aspects` |
| **Pipeline run** | One `ingest` or `rebuild`. | its own id | `pipeline_runs` |

## Derived things

These are calculated from the entities above. Some are stored for speed, but each one can always be recalculated from opinions.

| Term | Definition | Where it lives |
|---|---|---|
| **Mention** | A review that has at least one opinion about an aspect. One review counts as one mention of "room", however many room opinions it holds. | counted in `hotel_aspect_stats.mentions` |
| **Mention score** | The sum of a review's opinion scores for one aspect. "Clean, very comfortable room" is one mention, scoring clean + very comfortable. | added into `hotel_aspect_stats` |
| **Plain average** | A hotel's sum of mention scores for an aspect divided by its number of mentions. It's the hotel's own evidence, before any pull toward the typical score. | from `hotel_aspect_stats` |
| **Typical score (C)** | For one city and aspect: the sum of every mention score divided by the number of mentions. A city with fewer than 30 mentions of the aspect uses the aspect's typical score across all cities instead. | `pair_priors` |
| **m** | How many imaginary mentions at the typical score every hotel starts with. One m serves every aspect; it's estimated from the data and changes only when someone runs `pipeline estimate-m`. | `ranking_params` |
| **Hotel aspect score** | A hotel's Bayesian average for an aspect: (sum of its mention scores + m × C) / (mentions + m). A hotel with few mentions stays close to C, and its own plain average takes over as mentions grow. | `recommendations.score` |
| **Ranking** | The hotels in one city that have at least one mention of an aspect, ordered by hotel aspect score. The position is the **rank**. | `recommendations` |
| **City average** | The typical score C the hotels in one city are pulled toward for an aspect. When the city borrows C from all cities, the UI calls it the all-cities average. | `pair_priors` |
| **Best reviews** | A hotel's 3 reviews with the highest positive opinion score for an aspect. | a query, not stored |
| **Strongest / weakest aspects** | A hotel's 3 highest and 3 lowest aspect scores, among aspects with at least 2 mentions. No aspect appears in both lists. | a query, not stored |

Counting one mention per review follows the base project: its stored data held one score per review per aspect.

## Rules that always hold

**Places**
1. A hotel belongs to exactly one city. The same hotel name in two cities is two hotels.
2. A city's centre is the average position of its hotels that have coordinates. A hotel without coordinates still belongs to its city and still gets ranked, but it has no pin and doesn't count toward the centre.

**Reviews**

3. The same file never loads twice, and the same source review (the same source row and the same half) is stored once, even when batches overlap. Identical short texts from different reviewers ("Nothing", "Location") are separate reviews.
4. Every review is either praise or complaint, fixed when it's loaded, from the Kaggle half it came from.
5. A review belongs to exactly one hotel and one batch. Its original text is never changed. Only its cleaned text is rewritten, by stage s02 or by a rebuild.
6. Empty halves (`No Negative`, `No Positive`, blank) are never stored as reviews.

**Opinions and aspects**

7. Opinions only come from the extractor. Nobody adds or edits them by hand.
8. An aspect comes into existence only when the extractor first finds an opinion about it. The vocabulary grows; it isn't typed in.

**Scores and rankings**

9. Hotel aspect stats always equal what you'd get by adding up the opinions, `score_sq_sum` included. That's what makes a rebuild possible: drop the stats, recompute from opinions, and get the same answer.
10. A hotel is ranked for an aspect only if it has at least one mention of it. Whether to require more is an open decision.
11. A ranking is always replaced as a whole for one city and aspect. Nobody ever sees half an old ranking and half a new one.

**Who changes what**

12. Only the pipeline writes data. The API and UI only read.
13. Only one pipeline run happens at a time.

## A review's life

```
loaded (s01) -> cleaned and punctuated (s02) -> opinions extracted and scored (s03)
             -> counted into hotel aspect stats (s04) -> hotel re-ranked for touched aspects (s05)
```

A review records the last stage it finished. A rebuild sends every stored review back through s03 to s05, or s02 to s05 with `--from s02`.

## Words to use, words to avoid

| Say | Don't say | Why |
|---|---|---|
| review | row, record | A Kaggle row is two reviews. |
| opinion | mention, aspect | One review can hold several opinions about the same aspect. |
| mention | opinion | A mention is per review; opinions are per phrase. |
| aspect | keyword, tag, feature | `Tags` is a different Kaggle column, about the trip. |
| praise / complaint | positive / negative review | That avoids confusing the Kaggle half with the sentiment score, which can disagree with it ("No real complaints" sits in a praise half). |
| hotel aspect score | rating, stars | Kaggle's `Reviewer_Score` and `Average_Score` are star ratings. Our score comes from review text. |
| rank | position, place | |

## How the terms appear in the API

| Domain term | API field |
|---|---|
| City | `cities[]`, `cityId`, `hotel.city` |
| Hotel aspect score | `score` |
| Mentions | `mentions` |
| Rank | `rank` |
| City average | `cityAverage`, with `cityAverageScope` (`city` or `allCities`) |
| Plain average | `aspect.average` |
| Best reviews | `reviews[]` |
| Strongest / weakest aspects | `strongest[]`, `weakest[]` |
