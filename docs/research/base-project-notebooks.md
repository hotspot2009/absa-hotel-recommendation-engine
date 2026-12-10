---
created: 2026-12-06
type: reference
status: complete
tags: [absa, legacy, pipeline, data-lineage]
---

# The base project's notebooks: inputs and outputs

This doc covers the five notebooks in the base project's `codes/` folder, run in order 01 to 05, plus the Java jar that runs between 02 and 03. For each one it lists the files read and written in `codes/Stored Data/`, with their real shape. The new Python pipeline follows these steps, so this is its spec. The wider study of the base project is in [base-project-study.md](base-project-study.md).

I took the shapes by loading every file in `Stored Data/` on 2026-12-06. Before loading the pickles, I checked that they only call pandas, numpy and collections constructors. Row counts are what's stored now. Where a stored file doesn't match what the notebook code would produce, the doc says so.

## Lineage at a glance

Each step reads the step above it. Two files skip ahead: `sample_hotels.pickle` waits for step 04, and `best_reviews_dict.pickle` waits for the web app. Both are marked `(skips to ...)`.

```
   Hotel_Reviews_Sample.csv  +  Adjusted_Hotel_Info.csv
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ 01  Fitting Dataset                 │
  └─────────────────────────────────────┘
        sample_reviews.pickle
        sample_hotels.pickle              (skips to 04)
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ 02  Clean Reviews                   │   calls a remote punctuator
  └─────────────────────────────────────┘
        sample_reviews.pickle             (overwritten, now punctuated)
        raw_review_input_file.txt
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ StanfordAspectExtraction.jar        │   Java, not in the repo
  └─────────────────────────────────────┘
        java_output.txt
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ 03  Aspect Based Sentiment Analysis │   also reads sample_reviews.pickle
  └─────────────────────────────────────┘
        sample_review_w_aspects.pickle
        sample_review_w_aspects.csv       (a readable copy, not used again)
        best_reviews_dict.pickle          (skips to the web app)
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ 04  Build Database                  │   also reads sample_hotels.pickle
  └─────────────────────────────────────┘
        hotel_dict.pickle
        city_dict.pickle
        aspect_dict.pickle
        timeline_dict.pickle
                          │
                          ▼
  ┌─────────────────────────────────────┐
  │ 05  Web Integration  /  routes.py   │   also reads best_reviews_dict.pickle
  └─────────────────────────────────────┘
        nothing written: ranks hotels per search
```

The same flow as a table:

| Step | Reads | Writes |
|---|---|---|
| 01 Fitting Dataset | `Hotel_Reviews_Sample.csv`, `Adjusted_Hotel_Info.csv` | `sample_reviews.pickle`, `sample_hotels.pickle` |
| 02 Clean Reviews | `sample_reviews.pickle` | `sample_reviews.pickle` (overwritten), `raw_review_input_file.txt` |
| Java jar | `raw_review_input_file.txt` | `java_output.txt` |
| 03 Aspect Based Sentiment | `sample_reviews.pickle`, `java_output.txt` | `sample_review_w_aspects.pickle`, `sample_review_w_aspects.csv`, `best_reviews_dict.pickle` |
| 04 Build Database | `sample_review_w_aspects.pickle`, `sample_hotels.pickle` | `hotel_dict`, `city_dict`, `aspect_dict`, `timeline_dict` (all `.pickle`) |
| 05 Web Integration / `routes.py` | the four dicts from 04, `best_reviews_dict.pickle` | nothing |

## 01 Fitting Dataset

Takes the raw Kaggle sample. Turns each source row into two reviews, one positive and one negative, and tags each hotel with its city.

**Reads**

| File | Type | Shape | Columns used |
|---|---|---|---|
| `Hotel_Reviews_Sample.csv` | CSV | 6,445 rows x 17 cols; 5,891 after dropping blank rows | `Hotel_Address`, `Hotel_Name`, `Positive_Review`, `Negative_Review`, `Review_Date`, `Reviewer_Score` |
| `Adjusted_Hotel_Info.csv` | CSV | 1,154 rows | `Hotel`, `Address`, `Score`, `Latitude`, `Longitude` (coordinates fixed by hand where the source had none) |

The source CSV covers 1,153 hotels and only 6 review dates, 29 Jul 2017 to 3 Aug 2017. Its other 11 columns (`Tags`, `Reviewer_Nationality`, word counts, `lat`/`lng` and more) are never used.

**Writes**

| File | Type | Shape | Columns |
|---|---|---|---|
| `sample_hotels.pickle` | DataFrame | 1,154 rows | `Hotel`, `Address`, `Score`, `Latitude`, `Longitude`, `City` |
| `sample_reviews.pickle` | DataFrame | 11,782 rows (5,891 x 2) | `Hotel`, `City`, `Reviews`, `Date`, `Score` |

**Logic**

- City comes from the last word of the address: `Kingdom` maps to London, `Austria` to Vienna, `Netherlands` to Amsterdam, `France` to Paris, `Spain` to Barcelona, `Italy` to Milan, and anything else to `Another City`.
- The positive and negative frames are joined with `pd.concat` without resetting the index, so every index label appears twice. The stored pickle shows 5,891 duplicated labels.
- `Score` is the reviewer's score for the stay, not the hotel's average.

## 02 Clean Reviews

Restores punctuation, because the dependency parser in the next step needs sentence boundaries.

**Reads:** `sample_reviews.pickle` from 01.

**Writes**

| File | Type | Shape | Content |
|---|---|---|---|
| `sample_reviews.pickle` | DataFrame | same columns, overwritten in place | `Reviews` replaced with punctuated text |
| `raw_review_input_file.txt` | text | 43,539 lines | one punctuated review per line, the jar's input |

**Logic**

1. Splits on whitespace and puts back apostrophes the dataset stripped (`s` becomes `'s`, `t` becomes `'t`, and so on for 9 suffixes).
2. POSTs each review to `http://bark.phon.ioc.ee/punctuator`, a hosted RNN punctuation model (Tilk and Alumäe, Interspeech 2016), using IPython's `!curl`. It only runs inside Jupyter. The service timed out when I tried it on 2026-12-06.

**Stored data doesn't match.** The current `sample_reviews.pickle` still holds unpunctuated text: it's 01's output, not 02's. The text file has 43,539 lines, almost 4 times the 11,782 reviews. So it came from a bigger run that isn't in the repo. `REVIEW_BACKUP.pickle` (10,051 rows, columns `Hotel, City, Reviews, Date, Score, Mod`) looks like 02 caught mid-run: `Mod` holds the punctuated text before the column swap.

## Between 02 and 03: StanfordAspectExtraction.jar

```
java -jar StanfordAspectExtraction.jar raw_review_input_file.txt java_output.txt
```

**Reads:** `raw_review_input_file.txt`. **Writes:** `java_output.txt`, 43,539 lines, one per input line. Each line is a Python-style list of `(opinion, aspect)` pairs:

```
[("very comfortable","bed"), ("smart","bathroom"), ("friendly","staff"), ("quiet","location")]
```

The README says it uses Stanford CoreNLP enhanced dependencies. The jar and its source were kept on Google Drive and aren't in the repo. The exact rules were later recovered from the jar's bytecode ([aspect-extractor.md](aspect-extractor.md)). **Inferred from the output, before that:** it pairs a noun with its adjective modifier and keeps adverbs and negation in the opinion (`"not real"`, `"very comfortable"`). It also lemmatizes the aspect (`complaint`, not `complaints`).

## 03 Aspect Based Sentiment Analysis

Scores each aspect in each review, and keeps the 3 best reviews per hotel and aspect.

**Reads**

| File | Type | Shape |
|---|---|---|
| `sample_reviews.pickle` | DataFrame | from 02 |
| `java_output.txt` | tab-delimited text, read as one column | 43,539 lines |

**Writes**

| File | Type | Shape | Content |
|---|---|---|---|
| `sample_review_w_aspects.pickle` | DataFrame | 10,051 rows | `Hotel`, `City`, `Reviews`, `Date`, `Score`, `Aspect`, `Sentiment` |
| `sample_review_w_aspects.csv` | CSV | 10,051 rows | same table, so you can read it |
| `best_reviews_dict.pickle` | dict | 69,151 keys | `"Hotel Name_aspect"` -> `[(review_text, score), x3]`, empty slots are `("", -inf)` |

**Logic**

- `Aspect` is the raw jar line. `Sentiment` is a dict `{aspect: [positive_sum, negative_sum]}`, where each opinion phrase gets VADER's compound score on its own, with no sentence context.
- The best-review slot for a hotel and aspect is replaced when this review's running positive score for that aspect beats the weakest slot.
- The jar output is attached with `data['Aspect'] = pd.read_csv(...)`, which lines rows up by index label, not position. With 01's duplicated labels, both halves of a source row would get the same jar line. **Inferred.** The stored pickle has a clean 0..10,050 index, so the run that produced it didn't hit this.

**Stored data doesn't match**

- 10,051 rows is exactly 11,782 minus the 1,731 empty reviews: the dataset's literal `No Negative` (1,270) and `No Positive` (443), plus blanks. No notebook in the repo removes them, so that step was done by hand or in code that's gone.
- The stored `Reviews` text is unpunctuated, and the `Aspect` lists don't match `java_output.txt` past the first line. Row 1 has `("real","complaints")` where the text file has `("not real","complaint")`. The pickle came from an older jar run.

## 04 Build Database

Folds the reviews and hotels into the nested dicts the web app loads.

**Reads:** `sample_review_w_aspects.pickle` from 03 and `sample_hotels.pickle` from 01. Drops reviews with any missing field.

**Writes**

| File | Type | Size | Shape |
|---|---|---|---|
| `hotel_dict.pickle` | dict | 1,447 keys | `"Hotel Name_City"` -> `[address, hotel_score, lat, lng, city]` |
| `city_dict.pickle` | dict | 6 keys | city -> hotel count (Paris 427, London 395, Barcelona 208, Milan 158, Vienna 154, Amsterdam 105) |
| `aspect_dict.pickle` | OrderedDict | 419 keys | aspect -> mention count, most frequent first (`room` 8,321, `staff` 6,754, `location` 5,037) |
| `timeline_dict.pickle` | dict | 36 outer keys, 114,894 leaf entries | `outer_key -> city -> aspect -> [[hotel_key, pos+neg], ...]` |

**Stored data doesn't match**

- **`timeline_dict` is keyed by reviewer score, not date.** The code uses `row[4]`, and the comments say that's the date. All 36 outer keys in the stored pickle are floats (`2.9`, `3.8`, `4.6`, ...). The older copy in `before/timeline_dict.pickle` is keyed by the 6 dates. So a column shift between runs moved `row[4]` from `Date` to `Score`.
- `hotel_dict` has 1,447 hotels, but `sample_hotels.pickle` has 1,154. `before/hotel_dict.pickle` has the expected 1,154. A larger hotel table was used for the shipped run, and it isn't in the repo.
- The code's `aspect_dict` is a plain dict of every aspect; the older `before/aspect_dict.pickle` has 3,600. The shipped one is an OrderedDict of 419, sorted by count. It was filtered and sorted by a step that isn't in the notebook.

## 05 Web Integration

A scratchpad for the search ranking. It writes nothing. The same functions were copied into `codes/Library/normalize.py` and `scaler.py`, which `routes.py` uses.

**Reads:** all five pickles from 03 and 04.

**Writes:** nothing; it ends by printing `normalize_data('room', 'London, United Kingdom')`.

**Logic of `normalize_data(aspect, city)`**

1. Walk `timeline_dict` outer keys in insertion order and collect the `[hotel, score]` list for this city and aspect. Stop after 4 matching keys here, or 128 in `Library/normalize.py`. With 36 keys, the 128 cap never triggers.
2. Sum scores per hotel.
3. Drop hotels whose sum is below 0.
4. Min-max scale the rest to 0..100, then drop any hotel scoring exactly 0. That's always the lowest one.
5. Sort descending. `routes.py` keeps the top 20.

`get_location(results, hotel_dict)` adds address and coordinates for the map pins.

## Files in Stored Data that no notebook here writes

| File | What it is |
|---|---|
| `REVIEW_BACKUP.pickle` | 02 caught mid-run, see above |
| `sample_review.pickle` | 11,177 rows, `Hotel, Reviews, Date, Score`, no `City`: an older 01 output. Named in checkpoint `02 Aspect Based Sentiment Analysis` |
| `sample_hotel_info.pickle` | list of 1,153 `[hotel, {aspect: [pos, neg]}, n]`: an older per-hotel rollup, named in checkpoint `03 Build Database` |
| `sample_aspect_info.pickle` | dict of 3,189 `aspect -> [[score, hotel], ...]`: the same older design, inverted |
| `Timeline_Words.txt` | 27,483-line printed dump of an older `timeline_dict`, keyed by date, hotel names without city |
| `data_hotels.csv` | 1,142 hotels with `City`, an export of the hotel table |
| `testing.csv` | 1,154 hotels with `City`, same layout as `data_hotels.csv` but different rows |
| `before/*` | snapshots from an earlier 5-hotel test (547 reviews) and the date-keyed run |

`codes/Backup/` holds older copies of the same files. Its `Hotel_Reviews_Sample.csv` is byte-identical to the one in `Stored Data/`.

## What this means for the new pipeline

1. Every stage must be rerunnable from the raw CSV. In the base project the files that shipped came from at least three different runs.
2. The hidden steps need to be written down as code: dropping `No Negative`/`No Positive`, filtering aspects, and the larger hotel table.
3. Index alignment between stages should use a review id, not row position or pandas index labels.
4. Steps 02 and the jar depend on things that no longer exist. Their replacements, a local punctuator and a Python port of the jar, are settled in [architecture.md](../architecture.md), "Stack".
