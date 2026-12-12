---
created: 2026-12-11
type: plan
status: complete
tags: [absa, build-plan, bolt-f02, ranking, bayesian, ui]
---

# Build plan: F02, Bayesian ranking and UI changes

Bolt F02 replaces s05's plain average with the Bayesian average from [ranking.md](../../research/ranking.md), section 3 (steps 0 to C, and Z). It also makes six UI changes Niaz asked for on 2026-12-11 (track D): four layout and behaviour changes, a new action colour, and a cycling decorative icon on the home page. Every step ends with a check you can run. A step isn't done until its check passes and the output has been read. Built on 2026-12-11; what each check returned, and where the build differed from this plan, is in [F02-checks.md](../../reports/F02-checks.md).

## Why the ranking changes

With the plain average, a single review can top a ranking. Measured on the running database on 2026-12-11:

- 147 city and aspect rankings have 20 or more hotels. In 139 of them the first hotel rests on 1 mention, and in 145 on 2 or fewer.
- London "room" is led by Dorset Square Hotel: 1 mention, scored 1.3093. Two of its three opinions, "very efficient" and "friendly", describe the staff. The review has no full stop between "room" and "Very", so the extractor joined the sentences.
- 258 of 20,056 ranked scores pass 1, so the hotel dialog widens its bars to ±2 for those hotels. A bar's length then means different things in different dialogs.

The Bayesian average pulls each hotel toward a typical score C by m imaginary mentions:

```
score = (pos_sum + neg_sum + m × C) / (mentions + m)
```

## Decisions this plan takes

These came out of the 2026-12-11 discussion. Each one can still be changed before "build".

1. **One m for every aspect.** `pipeline estimate-m` estimates m per aspect with ranking.md's empirical Bayes method, over every aspect with at least 200 mentions, and stores the median, rounded to 2 decimals. If no aspect qualifies, m is 10.
   - Measured 2026-12-11: 14 aspects have 200 or more mentions. The estimate fails for 5 of them (the pronouns "it", "we", "i", "you" among them). The other 9 have a median of **12.4**.
   - The per-aspect estimates run from 4.4 (breakfast) to 68.1 (bed). At these sample sizes that spread is mostly noise, so one m is safer than one per aspect. Per-aspect m is in [backlog.md](backlog.md).
2. **Zero scores stay in.** ranking.md feared that zeros push m to 49 and flatten the ranking. That figure came from the base project's older run. On this pipeline's data, London "room" gives m = 13.1. The top 6 then sit between 0.271 and 0.300, on 2 to 11 mentions each, and Dorset Square drops to 11th. Fixing the zeros stays deferred ([F01 backlog](../F01/backlog.md), item 3).
3. **C is the city's typical score for the aspect**, weighted by mention: the sum of the pair's mention scores divided by its mentions. A pair with fewer than 30 mentions borrows C from the aspect across all cities. s05 stores C in a new table, `pair_priors`, so the pipeline and the API can't drift apart on the rule.
4. **One score everywhere.** The results list, the dialog and the strongest/weakest tables all read `recommendations.score`. The plain average is still sent, as `average`, so the dialog can say "average of N mentions".
5. **`cityAverage` becomes C.** A new field, `cityAverageScope`, says whether C came from the city (`city`) or from all cities (`allCities`), so the dialog never labels a borrowed number "London average".
6. **The dialog's bars run from −1 to +1 for every hotel.** A score past ±1 fills its half of the track, and the number beside it shows the real value.
7. **m changes only when `pipeline estimate-m` runs.** An ingest uses the stored m, so scores don't wobble with every batch. The first ingest into an empty database estimates m once, before s05. `estimate-m` re-ranks every pair.
8. **Still open, not decided here:** a minimum number of mentions (architecture.md, open decision 1) stays at 1. The Bayesian average makes it less needed, and it's still a one-line filter.

## The shape

```
Step 0  schema (V2) and contract (openapi.yaml)
          |
          +--> Track A  pipeline     A1 -> A2 -> A3 -> A4 -> A5 -> A6
          +--> Track B  API          B1 -> B2            needs V2 and openapi.yaml only
          +--> Track C  web          C1 -> C2            needs openapi.yaml only
          +--> Track D  UI changes   D1 to D6            needs nothing from step 0
          |
Step Z  integration
```

As in F01, tracks A to C don't depend on each other after step 0. Track B tests against its own fixture, and track C runs against the mock. Track D can start straight away: it doesn't touch the files track C changes (C edits `HotelDialog.vue`, the mock and `format.js`; D edits `App.vue`, `SearchView.vue`, `ResultsView.vue`, `Icon.vue`, `map.js` and `styles.css`). D1 to D4 are independent of each other. D5 comes after them, because it recolours what D2 and D3 add. D6 is independent of the others.

## Step 0: schema and contract

| # | Build | Done when |
|---|---|---|
| 0.1 | `db/migrations/V2__bayesian_ranking.sql`: `hotel_aspect_stats.score_sq_sum numeric(18, 8) NOT NULL DEFAULT 0`; table `ranking_params` (one row: `m numeric(8, 2)`, `estimated_at timestamptz`, `aspects_used integer`); table `pair_priors (city_id, aspect_id, prior numeric, scope text CHECK (scope IN ('city', 'all_cities')))`, primary key `(city_id, aspect_id)`; `pipeline_runs.kind` also allows `'estimate-m'`. V1 isn't touched. | `migrate` exits 0 on the existing `absa` database and on a fresh one. A second run reports the schema up to date. `flyway validate` passes, so V1's checksum is unchanged. The migration writes no data: `score_sq_sum` is filled by A4. |
| 0.2 | `docs/openapi.yaml`: `score` described as the Bayesian score; `AspectOfHotel` gains `average` (plain average); `cityAverage` described as C; `cityAverageScope` (`city` or `allCities`, nullable with `cityAverage`) on `RecommendationPage` and `AspectOfHotel`; examples updated to match. | The file parses, and every example validates against its own schema. `docs/logs.md` has the F02 entry for the change. |

## Track A: pipeline

| # | Build | Done when |
|---|---|---|
| A1 | **s04**: also add each mention's score squared into `score_sq_sum` | Domain rule 9 still holds, now including `score_sq_sum`: the stored stats equal a from-scratch `GROUP BY` over `review_aspects`, with zero differing rows. |
| A2 | **`pipeline estimate-m`**: ranking.md's `estimate_m` in SQL over `hotel_aspect_stats`, the median over qualifying aspects (`percentile_disc`, so the stored value is one of the estimates), written to `ranking_params`, then every pair re-ranked. Takes the run lock and records an `estimate-m` run. An ingest into an empty `ranking_params` estimates m before s05. | Unit tests on hand-made sums: a known noise and signal give the expected m; zero signal and zero degrees of freedom return no estimate; no qualifying aspect gives m = 10. On the sample, the stored m equals the design query's result (12.4 on 2026-12-11, recorded in `F02-checks.md`). Running it twice gives the same m and identical `recommendations`. |
| A3 | **s05**: the Bayesian score with the stored m and each pair's C. Writes `pair_priors` in the same transaction as the ranking. When a batch touches an aspect, every pair of that aspect that borrows its C is re-ranked too. | `recommendations` equals ranking.md section 3's SQL, run with the stored m, for every city and aspect. Ranks run 1..n with no gaps. Every ranked pair has one `pair_priors` row. A batch that adds Paris "room" mentions re-ranks Milan "room" if Milan borrows its C. A pair whose aspect wasn't touched is unchanged. |
| A4 | **`pipeline rebuild --from s04`**: copies `aspects` and `review_aspects` into staging unchanged, then runs s04 and s05 into staging and swaps. Nothing is re-parsed. `pair_priors` gets a staging copy like the other tables s05 writes. | After it runs, `review_aspects` is identical row for row, rule 9 holds, and `recommendations` equals A3's query. The run time is recorded in `F02-checks.md`. A read query keeps returning the old data until the swap. |
| A5 | **Incremental test (F01's A9, updated)** | Ingest the two date-split files one after the other, then run `estimate-m`. Ingest the whole file into a fresh database, then run `estimate-m`. Both give identical `hotel_aspect_stats`, `ranking_params.m`, `pair_priors` and `recommendations`. Between the two ingests, the second ingest uses the m stored by the first. |
| A6 | Pipeline tests updated (the plain-average query in `test_a6_to_a10_pipeline.py`, A8 to A10) | The full pipeline suite passes, unit and database tests, zero failures. |

## Track B: API

| # | Build | Done when |
|---|---|---|
| B1 | `ReadQueries`: `hotelAspect` returns `recommendations.score` plus the plain `average` and `mentions`; `rankedAspects` orders by `recommendations.score` among aspects with at least 2 mentions; `ranking` reads `cityAverage` and its scope from `pair_priors`. The javadoc on line 16 says Bayesian. | For every hotel on page 1 of London "room", the list's `score` equals the dialog's `aspect.score`. A pair with no ranked hotel still returns `total: 0` and `cityAverage: null`. |
| B2 | `fixture.sql` writes `ranking_params`, `pair_priors` and Bayesian `recommendations`, and `ApiIntegrationTest` expects the new values, each worked out by hand in a comment | `mvn verify` passes, zero failures, with every response validated against `openapi.yaml`. `LiveContractCheck` passes against the running stack. |

## Track C: web

| # | Build | Done when |
|---|---|---|
| C1 | **Hotel dialog**: bars fixed at −1 to +1 (`range` removed); the label is "{city} average" or "All-cities average" from `cityAverageScope`; a line "Average of N mentions: +1.31" under the bars; the scale note no longer names a range. | Computed-style check at 1280 and 640 px: a 0.26 score's bar is 13% of the track wide, and a score past 1 fills its half while the number shows the real value. The impeccable design detector reports nothing. The dialog works by keyboard with a visible focus ring. |
| C2 | `web/mock/server.mjs` serves the new examples; `format.js`'s comment drops "plain averages" | The app runs end to end against the mock with no console errors. |

## Track D: UI changes

Niaz's requests from 2026-12-11. UI work goes through `/impeccable` and follows [DESIGN.md](../../../DESIGN.md). Choices this plan makes:

- The GitHub link opens in a new tab, so the search the user is on stays open.
- The back button goes to the search page with the aspect and pin kept, rather than the browser's back. A results link opened from elsewhere would otherwise leave the app.
- The query bar's "Change search" button goes, because the back button does the same thing. The unknown-aspect state keeps its own "Change search".
- City labels hide once the map is zoomed in past city level (zoom 10 and up), so they don't cover hotels.
- **Action colour: lava `#e8501b`, with white labels.** It goes on filled buttons ("Next: choose area", "Search hotels", "Try again", the current page button and the round back button), the hotel rank markers and the user's pin. Mulberry keeps the structure: header, board headers, plates, city labels, the pressed list/map toggle and the focus ring. The selected marker stays lime. Ghost buttons and chips keep their grey borders. Hover darkens to `#cc4413`.
- **The cycling icon is decorative, all 30 icons (Niaz's call, 2026-12-11).** I recommended linking each icon to an aspect, which would have kept 17 of them. Niaz chose decorative with the full list. So the tile carries no aspect, count or link, and DESIGN.md records it as the one decorative element, an exception to its no-decoration rule. It's drawn in mulberry, because lava marks only things you can press.
- **Complaint colour: crimson `#b0213b`, replacing rust `#b84a1f`.** Lava sits close enough to rust (ΔE 21) to read as the same colour, so a lava button next to a complaint bar would look like a warning. Crimson covers everything rust did: negative score bars, error text, invalid-field borders and the error plate. On white it reads at 6.72:1, on the ground at 6.11:1, and on the error surface at 5.76:1, so the darker `--neg-on-tint` workaround is no longer needed.
- **Known contrast exception (Niaz's call, 2026-12-11).** White on lava measures 3.75:1. That passes the 3:1 minimum for large text and for shapes, but not the 4.5:1 that WCAG AA requires for normal-size text like a 14 to 16 px button label or a rank number. I recommended ink labels (4.71:1); Niaz chose white. The design detector will report this pair, and it's the one finding the checks below allow.

| # | Build | Done when |
|---|---|---|
| D1 | **GitHub link in the header.** "Hotel reviews from 6 European cities" (`railNote` in `App.vue`) is replaced by a GitHub mark and the word "GitHub", linking to `https://github.com/hotspot2009/absa-hotel-recommendation-engine`. `Icon.vue` gains the mark; it's a filled shape, unlike the stroked icons there now. | The header shows the link with that exact `href`, `target="_blank"` and `rel="noopener"`. No element contains "European cities". The link shows the 3px focus ring on the rail. The design detector reports nothing beyond the white-on-lava exception. |
| D2 | **City labels on the map, no dropdown.** The "Or pick a city" `<select>` and `pickCity`'s dropdown path are removed from `SearchView.vue`. Each city in the city list gets a label marker at its centre, styled as a city plate so it can't be mistaken for the user's pin. Clicking or pressing Enter on a label zooms to the city and drops the pin at its centre, as the dropdown did. | There is no `#city-select`. At zoom 9 and below, one label shows per city (6 on the sample data), and at zoom 10 and up none show. Clicking a label sets the plate to that city and enables "Search hotels". By keyboard alone, Tab reaches every label, Enter on one does the same as a click, and the focus ring is visible. A city that fails to load still shows the existing error plate. |
| D3 | **Results page without the header, and a round back button.** The header isn't rendered on `/results`, and the results page fills the screen height. The query bar starts with a round button holding a left arrow, named "Back to search" for screen readers, that goes to the search page. The query bar's "Change search" is removed. | On `/results` the header isn't in the DOM, and `.results`' computed height equals the window height at 1280 and 640 px. The back button is the first focusable element, has `border-radius: 50%`, and is at least 40 px across. Pressing Enter on it opens the search page with the aspect and pin still set. The design detector reports nothing beyond the white-on-lava exception. |
| D4 | **Pagination zoom bug.** `drawMarkers` fits the map to a 4 km box round the pin while a page is loading. When the API answers inside Leaflet's 250 ms zoom animation, Leaflet 1.9.4 drops the second fit (`_tryAnimatedZoom` returns early while `_animatingZoom` is set), so the map stays zoomed in. On the next click the fit goes through and it zooms out. Fix: don't fit the map while a page is loading. | Reproduced first, against the real API: clicking page 2, 3, 4, 3 alternates between zoomed-in and zoomed-out, with the before figures recorded in `F02-checks.md`. After the fix, the same clicks leave every marker of each page and the pin inside `map.getBounds()`, and the map moves once per click. |
| D5 | **Lava action colour and crimson complaints.** `styles.css` gains `--action: #e8501b` and `--action-hover: #cc4413`, used by `.btn-primary`, the current `.page-btn`, the back button and `.rank-marker span`. `map.js`'s pin fill changes from mulberry to lava. `--neg` becomes `#b0213b`, and `--neg-on-tint` is removed in favour of `--neg`. | Computed styles at 1280 px: `.btn-primary` and `.rank-marker span` have background `rgb(232, 80, 27)` and white text, and the current page button matches. The pin's path fill is `#e8501b`. A negative score bar and the error plate's text are `rgb(176, 33, 59)`. No `#b84a1f` or `#5b1a3a` is left on a button, a marker or the pin. The header, board headers, plates and city labels are still mulberry. The design detector reports only the white-on-lava pair. |
| D6 | **Cycling decorative icon beside the home heading.** 30 outline icons copied unchanged from Tabler Icons 3.57.0 (MIT), with its licence notice, into one module in `web/src/`, in Niaz's order: 1 bed `bed`, 2 newspaper `news`, 3 suitcase `luggage`, 4 shopping bag `shopping-bag`, 5 hotel building `building`, 6 calendar `calendar`, 7 picture frame `frame`, 8 chef `chef-hat`, 9 serving tray `bell-ringing`, 10 cocktail `glass-cocktail`, 11 microwave `microwave`, 12 signpost `directions`, 13 elevator `elevator`, 14 dumbbell `barbell`, 15 clothes hanger `hanger`, 16 towel warmer `wash`, 17 key `key`, 18 map pin `map-pin`, 19 luggage trolley `trolley`, 20 toiletry bottle `bottle`, 21 folded map `map`, 22 open book `book`, 23 swimming pool `pool`, 24 reception desk `desk`, 25 receptionist `user`, 26 bedside table `lamp`, 27 sunrise `sunrise`, 28 shower `bath`, 29 hanging picture `photo`, 30 beach `beach`. Tabler has no shower, tray or bedside-table icon, so those three use a bath, a service bell and a lamp. A square tile left of "Find a hotel by the one thing you care about" (above it on phones) shows one icon at a time in mulberry. It changes every 3 seconds with a 200 ms crossfade, and pauses while hovered. The tile is `aria-hidden`, since it carries no information. A small pause/play button next to it stays, because anything that moves on its own for more than 5 seconds needs a way to stop it (WCAG 2.2.2). | The module holds exactly those 30 icons, each byte-identical to the 3.57.0 file apart from the wrapper. Read through JS over 10 seconds, the icon changes every 3 seconds and runs in the listed order. Hovering stops it. The pause button, named "Pause icons" with `aria-pressed`, stops and restarts it by mouse and by keyboard. A screen reader meets only the pause button, not the icons. With reduced motion on, the icon doesn't change for 10 seconds and the pause button isn't shown. At 1280 px the tile sits left of the heading, and at 640 px above it. The icon stroke is `#5b1a3a`. The design detector reports nothing beyond the white-on-lava exception. |

**Follow-up changes after the build (Niaz, 2026-12-11).** Three changes to track D, built and checked the same day ([F02-checks.md](../../reports/F02-checks.md), "Follow-up changes"):

1. D6's pause button is removed. The icon still stops while hovered and under reduced motion. That leaves WCAG 2.2.2 unmet, recorded in DESIGN.md as a known gap.
2. D2's city labels become city pins: a smaller mulberry pin per city, named "Choose {city}", with the city's name on hover. Keyboard use is unchanged.
3. D3's back button moves to the right end of the query bar, last in the tab order.
4. A second round on D2: the city pins turn lava, and picking one zooms in one level and centres on the city, instead of jumping to zoom 12. The city your pin is in hides its own city pin, so the two lava pins never overlap.
5. Two decorative SVG illustrations on the search page background, drawn from Niaz's reference images: a flight path on the left, a hotel room on the right, kept in the side gutters and hidden below 1200 px.
6. The background art is taken off the search page again. The two SVG files stay in `web/src/assets/` for later.

## Step Z: integration

| # | Build | Done when |
|---|---|---|
| Z1 | The existing database moved to F02 | On the running stack: `migrate`, then `pipeline estimate-m`, then `pipeline rebuild --from s04`. Search "room" in London: Dorset Square Hotel isn't first. Open three hotels: each dialog's score equals its list score, and the bars run −1 to +1. `F02-checks.md` records how many of the 147 rankings with 20 or more hotels are led by a single mention, against 139 before. |
| Z2 | Live update | Ingest a new batch with the stack running. The next search shows the new ranking with no restart, and `ranking_params.m` is unchanged until `estimate-m` runs. |
| Z3 | The UI changes on the real stack | Through nginx on the running stack: the search page shows the GitHub link and the city labels with no dropdown. A search reaches the results page with no header. The back button returns to the search page with the search kept. Paging through 5 pages keeps each page's markers in view. Buttons, markers and the pin are lava, and complaint bars are crimson. The home page's icon tile cycles through the 30 icons and the pause button stops it. |

## Docs this bolt changes

Each change gets an entry in [logs.md](../../logs.md) in the same change as the code.

- **architecture.md:** the ranking row in "Stack", s04 and s05 in "How a batch flows through", `rebuild --from s04` in "Rebuilding after a scoring change", `estimate-m`, the V2 tables in "Database", where the API gets `cityAverage` and `average` in "API", and open decision 1's wording.
- **domain-model.md:** "Hotel aspect score" becomes the Bayesian score. New terms: "plain average", "typical score" (C) and "m". "City average" becomes C, with the all-cities fallback. Rule 9 covers `score_sq_sum`.
- **openapi.yaml:** step 0.2.
- **architecture.md, "UI":** step 2 becomes "Drop a pin, or click a city label on the map".
- Outside the three system docs: README "How it works", step 3; ranking.md's "Decided" line and open questions 3 and 4; DESIGN.md, which names the header rail as part of every screen, gets the results page without it, the round back button and the city label. DESIGN.md also gains an "Action" colour (lava), swaps rust for crimson under sentiment, rewords "The Sentiment Is Not Brand Rule" to keep sentiment off the action colour too, and records the white-on-lava contrast exception. Its motion section gains the cycling icon, the one thing on screen that moves on its own, with its pause control, and the overview notes it as the one decorative element.

Results go in `docs/reports/F02-checks.md`.
