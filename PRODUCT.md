# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Final app: Vue (plain JavaScript) + Spring Boot + PostgreSQL in Docker, Leaflet with OpenStreetMap tiles (see `docs/architecture.md`).

Reference UI: one self-contained static HTML file in `docs/ui-reference/`, filler data, Leaflet from a CDN. A later session rebuilds it in the final stack.

## Users

Two audiences, served by one flow:

- A traveller choosing a hotel in a city, who cares most about one thing (the room, the staff, the breakfast) and wants hotels ranked by what reviewers said about that thing.
- A reviewer (recruiter, engineer) looking at the project as a portfolio piece, who should see what the review-analysis pipeline produces.

## Product Purpose

Aspect-based hotel search. The user names an aspect, drops a pin on a map, and the app works out the city. It then lists hotels ranked by how reviewers talked about that aspect, with markers on a map and the reviews behind each ranking. Success: the traveller can pick a hotel on the aspect they care about, and the reviewer can see the analysis behind the pick.

## Positioning

Rankings come from aspect extraction over review text (aspect, opinion, sentiment per sentence), so the user ranks by "breakfast" or "staff" instead of by one overall star score.

## Operating Context

Rebuild of a 2019 university prototype (hotspot2009/3162). Data is the 3162 sample of European hotel reviews. A Python pipeline writes stats and rankings to Postgres; the API and UI only read.

## Capabilities and Constraints

- Search: free-text aspect with examples to pick from; location by a pin on the map, resolved to a city; results cover the whole city (no radius, by decision 2026-12-07).
- Results: map with markers for the current page of hotels, paginated hotel list.
- Hotel detail: searched-aspect score vs city average, mention count, top 3 and bottom 3 aspects (at least 2 mentions each), best reviews for the aspect with the aspect highlighted. The positive/negative split and reviewer details are deferred (`docs/furtherimprovements.md`, items 1 and 2).
- Desktop and phone.
- Ranking: hotels are ranked by the plain average of their review sentiment for the aspect (decided 2026-12-07, `docs/ranking.md`). The reference UI's score out of 10 is a placeholder.

## Evidence on Hand

No real data in the reference UI: hotel names, scores and reviews are filler and must be labelled as such. No testimonials, user counts or claims exist; none may be invented.

## Product Principles

- The aspect is the unit. Every screen answers "how good is this hotel at the thing I asked about".
- Show the evidence. A score always sits next to the reviews and counts behind it.
- Honest thin data. Many hotels have one mention of an aspect; the UI says so instead of hiding it.
- Hotels with no coordinates still appear in the list, without a marker.
