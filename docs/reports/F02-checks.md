---
created: 2026-12-11
type: audit
status: complete
tags: [absa, bolt-f02, checks, verification, bayesian, ui]
---

# F02 checks: what each build-plan check returned

Every step of [bolt F02's build plan](../bolt/F02/build-plan.md) ends with a check you can run. This is what each one gave when it ran on 2026-12-11, against the sample data (10,043 reviews) in the stack's `absa` database. The machine is described in [performance.md](performance.md).

## What changed in the ranking

| | Plain average (F01) | Bayesian average (F02) |
|---|---|---|
| Rankings with 20 or more hotels | 147 | 147 |
| ... led by a hotel with 1 mention | 139 | **88** |
| ... led by a hotel with 2 or fewer | 145 | 123 |
| Ranked scores past ±1 | 258 of 20,056 | 42 of 20,056 |
| London "room": Dorset Square Hotel | 1st (1.3093) | 11th |
| London "room": 1st | Dorset Square Hotel, 1 mention | Holiday Inn London West, 3 mentions (0.3052) |

m is **12.40**, the median of 9 aspects' estimates. Of the 5,903 ranked pairs, 116 have their own C (30 or more mentions) and 5,787 borrow it from the aspect across all cities. London "room" has C = 0.1799 from its own 1,060 mentions.

Two things this leaves, both in [backlog.md](../bolt/F02/backlog.md):

- **88 rankings are still led by one review.** The pull toward C works, but one review whose opinions add up to well past 1 still beats hotels with several ordinary reviews. A minimum number of mentions (architecture.md, open decision 1) is still the direct fix.
- **2,396 aspects have exactly one mention in the whole dataset.** Their all-cities C is that one mention's score, so the Bayesian score equals it and nothing is pulled. All 42 scores past ±1 are of this kind, for example London "shower choice" at +1.65.

## Step 0

| # | Result |
|---|---|
| 0.1 | `migrate` applied V2 to `absa` (from version 1) and to a fresh database (`absa_f02_fresh`, both migrations). A second run reported "Schema "public" is up to date". `flyway validate` passed for both migrations, so V1's checksum is unchanged. Straight after the migration: 20,056 stats rows with `score_sq_sum` all 0, and no `ranking_params` or `pair_priors` rows. |
| 0.2 | All 13 examples in `openapi.yaml` validate against their schemas (`jsonschema` 4.17.3, with OpenAPI's `nullable` mapped to JSON Schema). The same checker fails a copy with `cityAverageScope: town` and one with `average` removed, so it does catch errors. Logged in [logs.md](../logs.md). |

## Track A: pipeline

| # | Result |
|---|---|
| A1 | After `rebuild --from s04`: 0 stats rows differ from a from-scratch `GROUP BY` over `review_aspects`, `score_sq_sum` included. |
| A2 | 8 unit tests pass (`test_estimate_m.py`): a known noise and signal give m = 3/8; no degrees of freedom, identical-looking hotels and identical reviews give no estimate; no qualifying aspect gives m = 10; the median takes the middle of an odd count and the lower middle of an even one. On the sample, the stored m is 12.40 from 9 aspects, matching the design query. Two `estimate-m` runs in a row gave the same m and byte-identical `recommendations` (md5 `08bc3dec...`). Both are recorded in `pipeline_runs` as `estimate-m`. |
| A3 | `recommendations` equals ranking.md section 3's query with the stored m: 0 differing rows. `pair_priors` equals the same query's C and scope: 0 differing rows. No pair has gaps in its ranks, and every ranked pair has exactly one `pair_priors` row. In the incremental test, every borrowing pair of an aspect batch 2 touched was re-ranked, and no pair kept a stale C. |
| A4 | `rebuild --from s04` took **10 seconds** and parsed nothing. `review_aspects` and `aspects` are byte-identical before and after (md5 `3a7448c9...` and `e83cb324...`), 34,342 opinions. No staging table is left. A read during the rebuild saw the old rankings (test A10, `s04` case). Before it ran, the database was backed up with `pg_dump`. |
| A5 | The incremental test passes: batch 1, then batch 2, then `estimate-m`, against the whole file into a fresh database, then `estimate-m`. Stats, m, `pair_priors` and `recommendations` are identical. Batch 2 kept the m batch 1 stored. |
| A6 | The full pipeline suite passes: **45 passed**, 0 failed, in 6 minutes 12 seconds, seeded from `absa` (`ABSA_SEED_DB`). That's F01's 36, the 8 `estimate_m` tests, and A10 now run twice, from s03 and from s04. |

**Deviation from the plan: the order in Z1.** The plan said `migrate`, then `estimate-m`, then `rebuild --from s04`. That order is wrong: until the rebuild fills `score_sq_sum`, every aspect's noise is 0, so `estimate-m` falls back to m = 10. The right order is `migrate`, then `rebuild --from s04` (which estimates m when none is stored), then `estimate-m`. That's what ran, and AGENTS.md's gotchas now say so.

## Track B: API

| # | Result |
|---|---|
| B1 | On the rebuilt API, for all 10 hotels on page 1 of London "room", the list's `score` equals the dialog's `aspect.score`. `cityAverage` is 0.1799 with scope `city`. A known aspect with no London hotel still returns `total: 0` with `cityAverage` and `cityAverageScope` null. |
| B2 | `mvn verify`: **15 tests, 0 failures** (14 in `ApiIntegrationTest`, 1 in `SchemaValidationTest`), every response validated against `openapi.yaml`. The fixture uses m = 2, so every expected score is worked out in a comment. `LiveContractCheck` passed against the running stack: 10 responses valid. |

## Track C: web

| # | Result |
|---|---|
| C1 | At 1280 px, Durrants Hotel (London "room", +0.24) has a bar 12.13% of the track wide and the London average (+0.18) 8.99%, each its score times 50%. London "shower choice" at +1.65 fills its half (50%) and shows +1.65, labelled "All-cities average" because London borrows it. At 640 px the dialog fills the screen width and the same score still fills its half. The dialog opens with focus on Close, and shows "Average of 7 mentions: +0.35". The detector reports nothing beyond the white-on-lava exception. |
| C2 | The mock serves the new fields from `openapi.yaml`'s examples. `format.js` no longer says "plain averages". |

## Track D: UI changes

| # | Result |
|---|---|
| D1 | The header link has `href` `https://github.com/hotspot2009/absa-hotel-recommendation-engine`, `target="_blank"` and `rel="noopener"`, with the Tabler GitHub mark. No element contains "European cities". |
| D2 | No `#city-select`. 6 city labels at the start zoom, each `role="button"`, `tabindex="0"`, named "Choose {city}"; none at zoom 10 and closer. Pressing Enter on London set the plate to London, enabled "Search hotels" and moved focus to the pin. **Found while checking:** Leaflet 1.9 makes the labels focusable but ignores Enter, so the first build did nothing on Enter. Each label now has its own keydown handler for Enter and Space. |
| D3 | On `/results` the header isn't in the DOM, and `.results` is exactly the window height at 1280 px (768 of 768) and 640 px (900 of 900). The back button is the first element in the query bar, named "Back to search", `border-radius: 50%`, 44 by 44 px. It returns to the search page with the aspect and pin kept. "Change search" is gone from the query bar. |
| D4 | **Reproduced first** by switching the fix off: London "room", pages 2, 3, 4, 3 alternated between zoom 13 and 11, with only 7 and then 5 of 11 markers in view on the zoomed-in pages. With the fix: all 11 markers in view on every page, at a steady zoom 11. |
| D5 | Computed at 1280 px: `.btn-primary`, the rank markers, the current page button and the back button are `rgb(232, 80, 27)` with white text; the pin's fill is `#e8501b`. Crimson `rgb(176, 33, 59)` is on the error plate, the error heading, the error hint and the invalid search border. The board headers and city labels are still mulberry. The detector reports only white on lava (3.8:1), on the search page and 10 times on the results page. **Note:** the plan's check named "a negative score bar", but the Vue app has no rust bars: the dialog's bars are mulberry and grey, and the sentiment split is still in F01's backlog. Rust was only ever error colour here. |
| D6 | The module holds the 30 icons in Niaz's order plus 3 interface icons, each byte-identical to its Tabler 3.57.0 file inside the wrapper (checked by rebuilding every file), with Tabler's MIT notice. Measured over 13 seconds, the icon changed every 2,989 to 2,998 ms, in order (towel warmer, key, map pin). Hovering held it for 4 seconds. The pause button set `aria-pressed="true"`, showed the play icon and held it; pressing it again resumed. Tab reaches the brand, GitHub, then the pause button, which shows the 3px mulberry ring. The tile is `aria-hidden`, left of the heading at 1280 px and above it at 640 px, stroked `rgb(91, 26, 58)`. |

**Not checked in the browser:** reduced motion. The browser tools can't switch `prefers-reduced-motion` on, so the still icon and the hidden pause button under reduced motion rest on the code, not on a check.

## Step Z: integration

| # | Result |
|---|---|
| Z1 | The stack's database moved to F02 in the order above. Dorset Square Hotel is 11th for London "room". Every hotel on page 1 has the same score in the list and the dialog (B1), and the dialog's bars run −1 to +1 (C1). The single-mention leaders went from 139 to 88 of 147. |
| Z2 | With the stack running, a two-review test batch (two room complaints about Holiday Inn London West) took 63 seconds to ingest. The next API call showed it falling from 1st (0.3052) to 131st (0.1796), with no restart, and m stayed 12.40. The test batch was then removed by restoring a `pg_dump` taken just before it, and the database is back to 10,043 reviews with the same opinions. |
| Z3 | Through nginx on the rebuilt `web` container: the search page has the GitHub link, the icon tile with its pause button, and 6 city labels with no dropdown. Enter on Paris, then search: no header on the results page. Pages 2 to 5 kept all 11 markers in view, in lava. The back button returned to the search page with "staff" and Paris kept. |

## Follow-up changes (2026-12-11)

Niaz asked for three changes after the build. Each was checked in the browser against the real API at 1280 and 640 px, and the served bundle from the rebuilt `web` container contains `city-pin` and neither "Pause icons" nor `city-label`.

| Change | Result |
|---|---|
| Pause button removed | No pause button in the page. The icon still changed during a 7-second watch, and the tile is still left of the heading at 1280 px. The unused pause and play icons were taken out of `tabler-icons.js`. |
| City pins replace city labels | 6 city pins, each `role="button"`, `tabindex="0"`, named "Choose {city}" with the city as its `title`, filled `#5b1a3a` (lava since the second round, below). Enter on London set the plate to London, hid the city pins at the city zoom, enabled "Search hotels" and moved focus to your pin. |
| Back button on the right | At 1280 px it sits at 1212 to 1256 px in a 1280 px bar (24 px padding); at 640 px at 580 to 624 px, after the list/map toggle, on one row. It's the last focusable element in the bar. |

The design detector still reports only the white-on-lava pair. The removed pause button leaves WCAG 2.2.2 unmet: hover is the only way to stop the icon. DESIGN.md records it as a known gap.

### Second round: lava city pins, one zoom level

Checked through nginx on the rebuilt `web` container, with the Browser pane in view (a hidden pane pauses Leaflet's zoom animation, which made the first reading look like no zoom at all).

| Check | Result |
|---|---|
| Colour | Every city pin's fill is `#e8501b`. |
| Click London from the start view | The distance between the Amsterdam and Vienna pins doubled (scale 2.000), so the map zoomed in exactly one level. Your pin landed at the map's centre (offset 0, 0 px). London's own city pin is gone; the other 5 remain. The plate reads London, and focus is on your pin. |
| Enter on Paris | Another level in (scale 2.002 against the London view), Paris at the centre (0, 0 px), Paris's city pin hidden and London's back. |
| Design detector | Only the white-on-lava pair. |

**Found while checking:** focusing your pin straight after `setView` made Leaflet pan the focused marker into view in the middle of the zoom animation, which cut the zoom short and left the city off centre. The pin is now focused on the map's `moveend`.

### Background art on the search page

Two SVGs drawn from Niaz's reference images, `web/src/assets/home-flight.svg` (left) and `home-bedroom.svg` (right). Checked through nginx on the rebuilt `web` container.

| Check | Result |
|---|---|
| Placement at 1440 px | Flight path at x 0 to 300, bedroom at x 1132 to 1440. The content column runs from 340 to 1100, so the art stays 40 and 32 px clear of it. A screenshot, compared in a subagent, shows no overlap with any text or control. |
| Below 1200 px | Both are `display: none` (checked at 1024 px). |
| Accessibility | Both are `aria-hidden` with empty alt text; the page's accessibility tree doesn't list them. |
| Against the references | First draw: the bed and pillows ran past the right edge and the room had hard-cut top and bottom edges. Redrawn so the room sits in a rounded frame with a curved left sweep, the whole bed inside it, and the flight circle made a larger organic blob. The second screenshot showed nothing cut and soft edges. |
| Design detector | Only the white-on-lava pair. |

**Redrawn after Niaz's feedback (2026-12-11).** The first bedroom was a flat, front-on room in a short 540 by 320 frame, about 300 by 180 px on the page. It's now a taller 360 by 400 drawing in the reference's 3/4 perspective: a duvet that widens toward you, a tapering runner with a rounded end, overlapping pillows with edge tones and shadows, a lit lamp, lighter curtains, a clearer skyline and a stronger lilac sweep. At 1440 px it shows whole at 308 by 342 px (x 1132 to 1440, y 164 to 506), still 32 px clear of the column, with no horizontal scroll. A subagent compared three rounds of screenshots against the reference. The first version let the room bleed off the page, which cut away the bed and picture, so it was dropped. The third was judged "good enough to ship as decoration": every part of the bed readable, though smaller and flatter than the reference. The same review reported the icon tile as empty. Sampled 40 times over 8 seconds, the tile always held an icon at full opacity, so the screenshot had caught the 100 ms crossfade. The design detector still reports only white on lava.

**Taken off the page (2026-12-11).** Niaz asked for the art to come off the search page but the files to stay. The two `<img>` tags, their imports and every CSS rule added for them are gone; `home-flight.svg` and `home-bedroom.svg` are still in `web/src/assets/`. On the rebuilt `web` container the page has no `img` in the search view, no `home-art` rule in any loaded stylesheet, and `.first` is back to `position: static; overflow: visible`. The icon tile still renders.
