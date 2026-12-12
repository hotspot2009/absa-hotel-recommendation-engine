---
created: 2026-12-07
type: reference
status: complete
tags: [absa, ranking, bayesian-average, pipeline-s05]
---

# Ranking hotels for an aspect (stage s05)

Stage s05 turns `hotel_aspect_stats` into `recommendations`, the ranked hotel list the UI shows for one city and one aspect ([architecture.md](../architecture.md)). This doc compares three ways to compute that ranking: what the base project does now, a plain average, and a Bayesian average. Each one gets a worked example and the code it needs. **Decided 2026-12-07: plain average** (section 2). **Changed 2026-12-11, bolt F02: Bayesian average** (section 3), because single-review hotels did dominate: 139 of the 147 rankings with 20 or more hotels were led by one mention. F02 uses one m for every aspect, the median of the per-aspect estimates (12.40 on the sample), and a 30-mention threshold for the all-cities fallback ([F02 build plan](../bolt/F02/build-plan.md)).

## The data used here

Two datasets run through every section.

**A made-up example**: five London hotels and the aspect "room". Each number is one review's score for "room", from −1 to +1. The base project stored exactly this: one number per review per aspect.

| Hotel | Mentions | What reviewers said |
|---|---|---|
| A | 40 | 28 mild praise (+0.30), 12 mild complaints (−0.25) |
| B | 5 | 5 strong praise (+0.80) |
| C | 1 | 1 glowing review (+0.95) |
| D | 20 | 10 praise (+0.60), 10 complaints (−0.55) |
| E | 12 | 3 praise (+0.40), 9 complaints (−0.50) |

**Real data**: the base project's `sample_review_w_aspects.csv` (10,051 reviews), London and "room", the pair with the most data: 280 hotels, 986 mentions. It comes from the base project's older run, so the new pipeline's numbers will differ. Treat it as an illustration.

All numbers in this doc were computed by the code in it, on 2026-12-07.

## 1. What the base project does now

**How it works**

1. Add up every score per hotel. A = 28 × 0.30 − 12 × 0.25 = **5.40**, B = **4.00**, C = **0.95**, D = **0.50**, E = **−3.30**.
2. Drop negative totals. E goes.
3. Stretch the rest to 0..100 (min-max scaling): the highest total becomes 100, the lowest becomes 0. A = 100, B = 71.4, C = 9.2, D = 0.
4. Drop anything that scored 0. D goes, even though its total was positive.

Result: **A (100), B (71.4), C (9.2)**.

**What's wrong with it**

- **Volume beats quality.** A wins on 40 lukewarm mentions. B's reviewers all loved the room, but 5 mentions can't add up to 5.40.
- **One hotel always vanishes.** Whoever is last after step 3 scores exactly 0, so step 4 drops it.
- **Scores move when other hotels change.** Add Hotel F with one +0.20 review, and nothing about A to D changes, yet B goes 71.4 → 73.1, C 9.2 → 14.4, and D comes back at 5.8. With new batches arriving all the time, every score would jump on every batch.

**On real data.** base project ranks Britannia International Hotel Canary Wharf **2nd** for London rooms on 22 mentions. Its average, +0.151, is **below** the London average of +0.167. It shows 184 of the 280 hotels and drops the rest.

**Code** (for reference only; this is the behaviour being replaced):

```python
from dataclasses import dataclass

@dataclass
class AspectStats:
    """One row of hotel_aspect_stats: one hotel, one aspect."""
    hotel_id: int
    score_sum: float           # sum of per-review scores (pos_sum + neg_sum)
    mentions: int              # number of reviews that mention the aspect
    score_sq_sum: float = 0.0  # sum of squared per-review scores, only needed to estimate m

    @property
    def average(self) -> float:
        return self.score_sum / self.mentions


def rank_base_project(rows: list[AspectStats]) -> list[tuple[int, float]]:
    """Sum per hotel, drop negatives, min-max to 0..100, drop the 0."""
    kept = [r for r in rows if r.score_sum >= 0]
    if not kept:
        return []
    lo = min(r.score_sum for r in kept)
    hi = max(r.score_sum for r in kept)
    if lo == hi:
        scored = [(r.hotel_id, 50.0) for r in kept]
    else:
        scored = [(r.hotel_id, (r.score_sum - lo) / (hi - lo) * 100) for r in kept]
    return sorted([s for s in scored if s[1] > 0], key=lambda s: -s[1])
```

## 2. Plain average

**How it works.** Each hotel's total divided by its number of mentions.

| | C | B | A | D | E |
|---|---|---|---|---|---|
| Average | **+0.950** | +0.800 | +0.135 | +0.025 | −0.275 |

C wins on a single review. Evan Miller's article "How Not To Sort By Average Rating" (2009) lists this as a wrong solution: it's fine with lots of ratings and fails with a few.

**On real data, it fails badly, because our data is thin.** In the base project's data, **87%** of hotel and aspect combinations have exactly one mention, and 98% have three or fewer. For London rooms:

| Rank | Hotel | Mentions | Average |
|---|---|---|---|
| 1 | The Bloomsbury Hotel | 1 | +1.113 |
| 2 | 11 Cadogan Gardens | 1 | +1.065 |
| 3 | One Aldwych | 1 | +0.932 |
| 4 | Grange Fitzrovia Hotel | 1 | +0.830 |
| 5 | Mondrian London | 1 | +0.815 |
| 6 | Fielding Hotel | 2 | +0.770 |

6 of the top 10 rest on one review, and 12 of the top 20. Park Plaza London Riverbank, with 15 mentions averaging +0.289, falls to 71st.

**The usual patch is a minimum number of mentions.** Hide hotels below k mentions. With k = 3, London rooms keep 146 of 280 hotels, and the top 5 become St Pancras Renaissance (3 mentions, +0.567), Courthouse Hotel Shoreditch (3, +0.520), Arbor Hyde Park (5, +0.504), Rafayel Hotel Spa (3, +0.501) and Kingsway Hall (5, +0.496). That's better, but it's a hard cliff. A hotel with 2 glowing reviews is invisible, while one with 3 is fully trusted.

**Code**

```python
def rank_plain_average(rows: list[AspectStats], min_mentions: int = 1) -> list[tuple[int, float]]:
    """Average score per hotel. min_mentions hides hotels with too few mentions."""
    eligible = [r for r in rows if r.mentions >= min_mentions]
    return sorted(((r.hotel_id, r.average) for r in eligible), key=lambda s: (-s[1], s[0]))
```

The same in SQL, for one city and aspect. Stage s05 runs this for every touched pair (`pipeline/stages/s05_rank.py`):

```sql
SELECT ROW_NUMBER() OVER (ORDER BY (s.pos_sum + s.neg_sum) / s.mentions DESC, h.name, h.id) AS rank,
       s.hotel_id,
       (s.pos_sum + s.neg_sum) / s.mentions AS score
FROM hotel_aspect_stats s
JOIN hotels h ON h.id = s.hotel_id
WHERE h.city_id = :city_id AND s.aspect_id = :aspect_id AND s.mentions >= :min_mentions;
```

Ties are broken by hotel name (unique within a city), then id. Breaking ties by id alone would make the order depend on the order hotels were first loaded in, so two databases holding the same reviews could rank tied hotels differently, and build-plan A9 compares exactly that. The scores are exact `numeric`, so a tie is a real tie, not a rounding accident.

## 3. Bayesian average

**How it works.** Every hotel starts with **m** imaginary mentions at a typical score **C**. Its real mentions are added on top:

```
score = (sum of the hotel's scores + m × C) / (number of mentions + m)
```

You can read it as a blend of the hotel's own average and C. The weight on the hotel's own average is **n / (n + m)**. With m = 10, a hotel with 5 mentions is trusted 33% (5/15), and one with 40 mentions 80% (40/50). As mentions pile up, the hotel's own average takes over. So m answers one question: how many mentions before a hotel's own opinion counts as much as the typical score?

On the made-up data, with C = +0.097 (the average of all 78 mentions) and m = 10:

| Hotel | Calculation | Score | Display (0..100) |
|---|---|---|---|
| B | (4.00 + 10 × 0.097) / (5 + 10) | **+0.331** | 66.6 |
| C | (0.95 + 0.97) / (1 + 10) | +0.174 | 58.7 |
| A | (5.40 + 0.97) / (40 + 10) | +0.127 | 56.4 |
| D | (0.50 + 0.97) / (20 + 10) | +0.049 | 52.4 |
| E | (−3.30 + 0.97) / (12 + 10) | −0.106 | 44.7 |

C's single +0.95 counts, but only lifts it to +0.174. B's five strong reviews are enough for first place.

### Choosing the typical score C

For London rooms, three candidates:

| Prior | Value |
|---|---|
| London + room | +0.167 |
| Room, all cities | +0.178 |
| London, all aspects | +0.143 |

"A typical London room" is the fair baseline for a London hotel's room, so city + aspect is right in principle. The risk is a rare pair, such as Milan and "elevator", having too few mentions for a stable average. The code below uses city + aspect when that pair has at least 30 mentions, and otherwise the aspect across all cities. The 30 is a starting value to tune.

### Choosing m

Three ways:

1. **Rule of thumb.** Use the typical mentions per hotel. For London rooms that's 3.
2. **Judgment.** Pick a number that feels right, such as 10.
3. **Estimate it from the data** (empirical Bayes). Compare how much reviews of the **same** hotel disagree with each other (noise) with how much hotels **really** differ from each other (signal). m = noise ÷ signal. Noisy reviews and similar hotels give a big m, so single hotels are trusted less.

Method 3 on real London rooms:

| Mentions counted | Noise | Signal | m |
|---|---|---|---|
| All | 0.088 | 0.0018 | **49** |
| Only non-zero scores | 0.108 | 0.0067 | **16** |

With all mentions, m comes out at 49, and the top 10 are squeezed between +0.187 and +0.198, practically a tie. Section 4 explains why.

### On real data

London rooms, C = +0.167, m = 49:

| Hotel | Mentions | Own average | Base project rank | Plain average rank | Bayesian rank |
|---|---|---|---|---|---|
| Arbor Hyde Park | 5 | +0.504 | 4 | 24 | **1** |
| Kingsway Hall Hotel | 5 | +0.496 | 5 | 27 | **2** |
| Park Plaza London Riverbank | 15 | +0.289 | 1 | 71 | 3 |
| The Bloomsbury Hotel | 1 | +1.113 | 55 | 1 | 15 |
| Britannia International Hotel Canary Wharf | 22 | +0.151 | 2 | 126 | **205** |

- Britannia, whose average is below London's, drops from 2nd to 205th.
- Bloomsbury's one glowing review gets credit, at 15th, without being trusted outright.
- Every hotel with a mention is ranked; none are dropped.

### Code

```python
from statistics import mean, pvariance


def prior_mean(pair_rows: list[AspectStats], aspect_rows_all_cities: list[AspectStats],
               min_pair_mentions: int = 30) -> float:
    """Typical score C: this city + aspect, or the aspect across all cities if the pair is thin."""
    rows = pair_rows if sum(r.mentions for r in pair_rows) >= min_pair_mentions else aspect_rows_all_cities
    return sum(r.score_sum for r in rows) / sum(r.mentions for r in rows)


def estimate_m(rows: list[AspectStats]) -> float | None:
    """Empirical Bayes: m = noise between reviews / real spread between hotels.

    Returns None when the data can't support an estimate (caller uses a default).
    """
    multi = [r for r in rows if r.mentions >= 2]
    dof = sum(r.mentions - 1 for r in multi)
    if dof == 0:
        return None
    # pooled within-hotel variance, from sums only: sum((x - mean)^2) = sum_sq - sum^2 / n
    noise = sum(r.score_sq_sum - r.score_sum ** 2 / r.mentions for r in multi) / dof
    signal = pvariance([r.average for r in rows]) - mean(noise / r.mentions for r in rows)
    if signal <= 0:
        return None  # hotels look identical at this sample size
    return noise / signal


def rank_bayesian(rows: list[AspectStats], prior: float, m: float) -> list[tuple[int, float]]:
    """(sum + m * prior) / (n + m), highest first."""
    scored = ((r.hotel_id, (r.score_sum + m * prior) / (r.mentions + m)) for r in rows)
    return sorted(scored, key=lambda s: (-s[1], s[0]))


def to_display(score: float) -> float:
    """Fixed 0..100 scale. Unlike min-max, it doesn't move when other hotels change."""
    return max(0.0, min(100.0, (score + 1) * 50))
```

`estimate_m` needs only sums, so it works on `hotel_aspect_stats` without reading individual reviews. On the real data it gives the same 48.5 and 16.0 as computing from every review directly.

The same in SQL, for one touched city and aspect; s05 runs this since bolt F02, with the m from `ranking_params`. First the prior, then the ranking, replaced in one transaction so the API never sees a half-written list:

```sql
-- 1. typical score C, falling back to the aspect across all cities
WITH pair AS (
  SELECT SUM(s.pos_sum + s.neg_sum) AS total, SUM(s.mentions) AS n
  FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id
  WHERE h.city_id = :city_id AND s.aspect_id = :aspect_id
), any_city AS (
  SELECT SUM(pos_sum + neg_sum) AS total, SUM(mentions) AS n
  FROM hotel_aspect_stats WHERE aspect_id = :aspect_id
)
SELECT CASE WHEN pair.n >= :min_pair_mentions THEN pair.total / pair.n
            ELSE any_city.total / any_city.n END AS prior
FROM pair, any_city;

-- 2. rank and replace
BEGIN;
DELETE FROM recommendations WHERE city_id = :city_id AND aspect_id = :aspect_id;
INSERT INTO recommendations (city_id, aspect_id, rank, hotel_id, score)
SELECT :city_id, :aspect_id,
       ROW_NUMBER() OVER (ORDER BY b.score DESC, b.name, b.hotel_id),
       b.hotel_id, b.score
FROM (
  SELECT s.hotel_id, h.name,
         (s.pos_sum + s.neg_sum + :m * :prior) / (s.mentions + :m) AS score
  FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id
  WHERE h.city_id = :city_id AND s.aspect_id = :aspect_id AND s.mentions > 0
) b;
COMMIT;
```

The Python and the SQL give identical results on the made-up data ([checked](../reports/F01-checks.md#design-phase-checks-postgres-16)).

### What it needs from the rest of the pipeline

- **One extra column.** `hotel_aspect_stats.score_sq_sum`, the sum of squared per-review scores. It's needed only to estimate m, and it updates by addition like the other sums.
- **New batches.** A batch adds to each hotel's sums and counts, and to the city and aspect totals behind C. A score is then one division. Only touched pairs are re-ranked, as s05 already does for the plain average ([architecture.md](../architecture.md)).
- **m on a schedule.** Re-estimate m per aspect on a schedule, not on every batch, so scores don't wobble each time reviews arrive. If the estimate fails (returns `None`), fall back to a default m.
- **Display.** The fixed 0..100 scale is stable but tight; the top 8 London hotels with zeros dropped all fall between 74.1 and 75.3. Show the rank and "based on N opinions" next to it, so a user can see when a high place rests on one review.

## 4. A problem for every formula: 62% of scores are exactly 0

Of the 986 London room mentions, **62%** scored exactly 0. Here are the VADER scores the base project gave common opinion words for "room":

| VADER gave | Words |
|---|---|
| Positive | clean +0.40, nice +0.42, comfortable +0.51 |
| Negative | dirty −0.44, noisy −0.18 |
| **Zero** | **small, very small, tiny, cramped, spacious, quiet**, double, single, twin, had |

The zeros mix two different things:

- **Not opinions:** "double room", "twin room", "had a room". These should be ignored.
- **Real opinions VADER doesn't know:** "small", "cramped" and "spacious" matter for hotel rooms, but VADER's general word list scores them as neutral.

Keeping the zeros pulls every hotel toward the middle, which is why m came out at 49. Dropping them throws away every "small room" complaint, and it put hotels with one or two opinions back at the top (the Fielding Hotel ranks 1st on a single opinion). Ranking can't fix this; the fix belongs in stage s03.

### How big it is, across all aspects

I took every review where an aspect has exactly one opinion, so each score belongs to one word. That's 25,799 pairs, and **70.8%** of them score exactly 0. The zero words have a long tail: 4,502 distinct words, and the 200 most common cover only half of the zero pairs. So a hand-written list alone can't fix this.

### What the zeros are

| Kind | Share of zeros | Examples | Where it comes from |
|---|---|---|---|
| Nouns | 34% | room, staff, station, service, facilities | The extractor's rule 2 takes a direct object as the "opinion" (quirk 6 in [aspect-extractor.md](aspect-extractor.md)). |
| Verbs | 16% | had, was, have, is, get | The same rules picking up the verb. |
| Mostly adjectives | 50% | small, comfy, double, next, few | Mixed: some are opinions, some just describe. |

The split is rough. It uses a hand-written verb list and treats "the word also appears as an aspect" as meaning it's a noun.

### Telling opinions from description: the praise/complaint label

Every review came from the Kaggle **Positive_Review** or **Negative_Review** field, a label the base project threw away. Matching the stored reviews back to their field gives a baseline: 54% of pairs come from praise halves. A word VADER scores 0 but that appears mostly on one side is an opinion word VADER doesn't know.

| Word | In praise | In complaints | Praise share | What it is |
|---|---|---|---|---|
| very small | 3 | 64 | 4% | complaint |
| small | 34 | 155 | 18% | complaint |
| tiny | 7 | 25 | 22% | complaint |
| spacious | 27 | 2 | 93% | praise |
| comfy | 75 | 2 | 97% | praise |
| quiet | 48 | 0 | 100% | praise |
| next | 40 | 36 | 53% | describes only |
| few | 29 | 30 | 49% | describes only |
| double | 10 | 20 | 33% | describes only, mild lean |

VADER also scores "expensive", "slow", "cold" and "modern" as 0, and each of them appears mostly on one side.

### Proposed fixes, in order (not decided)

**Fix 1: an opinion must be an adjective.** Stanza tags each word's part of speech. Checked on our downloaded models:

```
We/PRON had/VERB a/DET double/ADJ room/NOUN near/ADP the/DET station/NOUN
The/DET room/NOUN was/AUX small/ADJ but/CCONJ comfy/ADJ
```

A pair whose opinion isn't an adjective is dropped in stage s03. Rule 4 (passive verb + adverb) keeps its adverb, the one exception. This removes the noun and verb zeros, about half, at the source, and fixes extractor quirk 6 at the same time.

**Fix 2: learn a hotel word list from the praise/complaint labels.** For each adjective VADER scores 0 that appears at least 15 times:

- **Leans strongly one way** (for example, at least twice as common on one side as the baseline): add it to VADER's word list, with its lean as the strength.
- **Balanced:** mark it as descriptive. It isn't counted at all, neither its score nor as a mention.

In NLTK 3.10.4, VADER keeps its words in a plain dict, `SentimentIntensityAnalyzer.lexicon`, built from its word file at startup, so the hotel words are added to that dict. VADER's README gives its scale as −4 (extremely negative) to +4 (extremely positive). "small" would get about −1.65 and "quiet" about +3.7. VADER's squashing formula, `score / sqrt(score² + 15)`, then turns those into roughly −0.39 and +0.69 for the word on its own. That's worked out from VADER's code, not run.

**Fix 3: a person approves the list.** Data learns which words appear together with praise, not what words mean:

| Word | Praise share | Problem |
|---|---|---|
| public | 87% | from "close to public transport", not an opinion |
| walking | 89% | from "walking distance" |
| told, working | strongly complaint | "I was told…", "not working" |

The pipeline proposes words and a person approves them. The approved list lives in the repo as one reviewed file (for example `hotel_lexicon.csv`), which stage s03 loads. Of the 82 adjective-like words used 15 or more times, 37 lean strongly, 23 are balanced, and the rest are in between.

**Later, if evidence builds up: aspect-specific words.** Some words flip with the aspect. "long day" and "long time" lean complaint, while "long" on its own is balanced. The data for this is thin, and "small" leans negative almost everywhere. So the plan is one global list, with per-aspect overrides only where the data supports them.

**Rare unknown adjectives** (the long tail) stay at 0 and count as descriptive, so they aren't counted. An unknown word shouldn't drag a hotel toward the middle.

### What it means for ranking

After these fixes, a hotel's count is **opinions**, not mentions, so counts shrink. Only 191 of 280 London hotels had any non-zero opinion about the room. A plain average gets weaker as counts shrink: before the fix, 6 of the top 10 London room hotels already rested on one review. Pairing a plain average with a minimum of 3 opinions kept 146 of 280 hotels in the earlier test, and its top 5 had 3 to 5 mentions each.

These numbers come from the base project's older run, which didn't lowercase consistently ("Small" and "Comfy" appear separately). The new pipeline lowercases.

## Side by side (made-up data)

| Formula | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| The base project (sum + min-max) | A | B | C | D *(dropped)* | E *(dropped)* |
| Plain average | C | B | A | D | E |
| Bayesian average (m = 10) | B | C | A | D | E |

Also considered: the **Wilson lower bound**, which Evan Miller's article recommends for thumbs-up/down data. It ranks the made-up data B, A, D, C, E and needs no m. It counts each mention only as positive or negative, so "okay" (+0.30) weighs the same as "stunning" (+0.95). Our pipeline produces sentiment strength, and Wilson would throw it away.

## Open questions

1. ~~Which formula for s05.~~ Decided: **plain average** (section 2) on 2026-12-07, replaced by the **Bayesian average** (section 3) in bolt F02. Still open: whether to add a minimum number of mentions, such as 3 ([architecture.md](../architecture.md), open decision 1).
2. ~~Zero scores.~~ Deferred to [backlog.md](../bolt/F01/backlog.md), item 3.
3. ~~The prior fallback threshold and the default m.~~ Decided in bolt F02: 30 mentions, and m = 10 when no aspect has the 200 mentions an estimate needs.
4. A minimum-mentions rule on top of the Bayesian average. Open again: it's the same question as open question 1.
