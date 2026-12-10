---
created: 2026-12-06
type: reference
status: complete
tags: [absa, legacy, hotel-reviews, flask, nlp]
---

# The base project: how it worked and what to keep

The base project, [hotspot2009/3162](https://github.com/hotspot2009/3162), was the first version of this project: an aspect-based hotel search for six European cities, built between 22 Dec 2018 and 10 Feb 2019 (24 commits). You pick a city, type an aspect such as "room" or "staff", and it ranks hotels by how positively reviewers talked about that aspect. It ran on Heroku; that app is gone (the URL returned 404 on 2026-12-06).

This page is the study of that repo, so the rebuild in this repo can reuse what worked and skip what didn't. Everything here comes from reading the code, the data files and `Code Deliverables.pdf` in the clone at `reference/clones/3162`. Items marked **inferred** are my reading of the evidence, not something the code states.

## The shape

```
Kaggle hotel reviews CSV (sample: 6,445 lines, 5,891 rows)
  01 Fitting Dataset.ipynb      split each row into a positive and a negative review, tag the city
  02 Clean Reviews.ipynb        restore punctuation via a remote RNN punctuator (HTTP call per review)
  StanfordAspectExtraction.jar  dependency parse -> (opinion word, aspect) pairs per review   [not in repo]
  03 Aspect Based Sentiment     VADER score per opinion word, summed per aspect; keep top 3 reviews per hotel+aspect
  04 Build Database             fold everything into nested dicts, pickle them
  routes.py (Flask)             load the pickles at startup, rank on each search, render map + list
```

```
 hotspot2009/3162/
 |-- routes.py                 # Flask app: 2 routes, loads 5 pickles at import time
 |-- Procfile                  # gunicorn routes:app (Heroku)
 |-- requirements.txt          # web app deps only; notebooks need pandas + nltk, not listed
 |-- codes/
 |   |-- 01..05 *.ipynb        # the offline pipeline, run by hand in order
 |   |-- Library/normalize.py  # the ranking function used by the web app
 |   |-- Library/scaler.py     # min-max scaling to 0..100
 |   |-- Stored Data/          # inputs, intermediates and the pickles the app serves (~60 MB in git)
 |   `-- Backup/               # older copies of Stored Data
 |-- templates/                # Materialize + Leaflet pages
 |-- static/                   # vendored materialize, leaflet, sprite logo
 `-- backup/*.zip              # early Flask experiments
```

## How a search worked, step by step

1. **Data prep.** Notebook 01 read a sample of the Kaggle reviews CSV. Each row has a `Positive_Review` and a `Negative_Review` field; the notebook stacked them into one `Reviews` column, so one source row became two reviews. City came from the last word of the address (`Kingdom` became London, `Austria` became Vienna, and so on). Hotel coordinates came from a hand-fixed file, `Adjusted_Hotel_Info.csv`, with 1,154 hotels.
2. **Punctuation.** The dataset's review text has no punctuation, which breaks a dependency parser. Notebook 02 patched split contractions by hand (`s` back to `'s`), then sent each review to `http://bark.phon.ioc.ee/punctuator` with an IPython `!curl` call. That service timed out when I tried it on 2026-12-06. The punctuated text went to `raw_review_input_file.txt`, one review per line (43,539 lines).
3. **Aspect extraction.** A Java program, `StanfordAspectExtraction.jar`, read that file and wrote `java_output.txt`: one line per review, each a list of `(opinion, aspect)` pairs such as `("very comfortable","bed")`. The jar and its source lived on Google Drive and are not in the repo.
4. **Sentiment.** Notebook 03 ran NLTK VADER on each opinion word alone and took the compound score. For each review it summed positive and negative scores per aspect. In the same pass it kept the 3 best reviews per `hotel_aspect` key, judged by that review's positive score for the aspect.
5. **Database.** Notebook 04 built four dicts and pickled them. The web app loads these, plus the best-reviews dict, into memory on startup.
6. **Search.** The form posts a city and a lowercased aspect to `/homepage`. `normalize_data` collects every `[hotel, score]` entry for that city and aspect, sums the scores per hotel, drops hotels whose sum is negative, scales the rest to 0..100, and sorts. The route keeps the top 20, plots them on a Leaflet map, and shows each with a "Reviews" modal holding its top 3 reviews for that aspect.

## The data the app served

```
hotel_dict:    { "Hotel Name_City": [address, score, lat, lng, city] }         # 1,447 hotels
city_dict:     { city: hotel_count }                                           # 6 cities
aspect_dict:   OrderedDict{ aspect: mention_count }                            # 419 aspects, feeds autocomplete
best_reviews:  { "Hotel Name_aspect": [(review_text, score) x 3] }
timeline_dict: { outer_key: { city: { aspect: [[hotel_key, pos+neg score], ...] } } }
```

The notebook calls the outer key of `timeline_dict` a review date. In the shipped pickle all 36 outer keys are reviewer scores (`2.9`, `3.8`, ...). The older `before/timeline_dict.pickle` is keyed by the 6 review dates. It doesn't change the ranking, since the search sums across every outer key anyway (see problem 3).

Per-file shapes and lineage for every notebook are in [base-project-notebooks.md](base-project-notebooks.md).

## Problems worth knowing before the rebuild

1. **The ranking rewards volume.** Scores are summed, not averaged. A hotel with 40 lukewarm mentions of "room" beats one with 5 glowing ones. Nothing accounts for how many reviews a hotel has.
2. **The lowest qualifying hotel always disappears.** After min-max scaling, the bottom hotel scores exactly 0, and `normalize_data` keeps only scores above 0. So every result list silently loses one hotel.
3. **The 128-key cap does nothing.** `normalize_data` stops after 128 outer keys of the timeline. The shipped timeline has 36 keys, so the cap never triggers.
4. **Sentiment ignores context.** VADER scores the opinion word on its own, so `("aside great","wrap")` from "even a wrap would be great" counts as praise for the wrap. Negation only works when the extractor happened to include it, as in `("not real","complaint")`.
5. **Aspects are noisy.** Of the 419 aspects shown in autocomplete, the most frequent include `it`, `i`, `we`, `they`, `you`, `this`. Synonyms are never merged, so `room` and `rooms` are separate aspects.
6. **The dataset's own praise/complaint label is thrown away.** Splitting each Kaggle row into a positive and a negative text, then scoring both the same way, throws away the label the dataset already gives you (which half is praise and which is complaint).
7. **The stored files don't match each other.** `sample_review_w_aspects.csv` has 10,051 rows and unpunctuated text. `raw_review_input_file.txt` has 43,539 punctuated lines. Notebook 01's saved output says 11,782 reviews. The served `hotel_dict` has 1,447 hotels, but the hotel table has 1,154. These came from different runs plus some steps done by hand, so the repo can't reproduce the pickles it serves.
8. **Hotels with the same name in two cities collide** in `best_reviews`, whose key is name plus aspect with no city.
9. **The reviews modal uses the hotel name as an HTML id**, spaces included (`href="#Hotel Arena"`), which isn't a valid fragment target. **Inferred:** the modal failed to open for multi-word hotel names.
10. **GET `/homepage` returns nothing**, so Flask raises a 500. Only POST is handled.
11. **The pipeline only runs on Windows inside Jupyter.** Paths use backslashes (`'Stored Data\Hotel_Reviews_Sample.csv'`), and punctuation uses IPython's `!curl`. The PDF's claim that it ran on all three operating systems applies to the web app, not the notebooks.
12. **Two external dependencies are gone or unreachable:** the jar (on Google Drive, not in git) and the punctuator service.
13. **The data lives in git.** About 60 MB of pickles, CSVs and a duplicate `Backup/` folder, all loaded into memory at startup. The PDF names this limit itself and suggests a SQL database.

## What carries into the rebuild

Decided 2026-12-06: the new pipeline follows notebooks 01 to 05 stage by stage, in Python, writing to PostgreSQL. A Spring Boot API and a Vue app with a Leaflet map read from it, all in Docker. See [architecture.md](../architecture.md).

Kept from the base project:

- The product idea: rank hotels in a city by sentiment on the aspect you care about, and show the reviews that back it up.
- The UI flow: city plus aspect in, map plus ranked list plus top reviews out.
- The five-stage pipeline order.
- The hand-corrected hotel coordinates in `Adjusted_Hotel_Info.csv`, if we stay on the same dataset.

Since settled ([architecture.md](../architecture.md), "Stack"): the punctuator model runs locally through a numpy port, the jar's rules are ported to Python on Stanza (problems 4, 11, 12), ranking uses a plain average (problems 1, 2), and the aspect list grows from extraction instead of being fixed (problem 5).

## Source data

The CSV columns (`Hotel_Address`, `Additional_Number_of_Scoring`, `Review_Date`, `Average_Score`, `Positive_Review`, `Negative_Review`, `Reviewer_Score`, `Tags`, `lat`, `lng`, ...) and the six cities match a public Kaggle dataset of European hotel reviews. The notebook only says "raw csv file obtained from Kaggle". **Inferred:** it's the "515K Hotel Reviews Data in Europe" dataset. Confirm that before depending on it.
