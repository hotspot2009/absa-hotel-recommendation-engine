# absa-hotel-recommendation-engine

Aspect-based hotel search. Pick a city and an aspect you care about (room, staff, breakfast) and get hotels ranked by how reviewers talked about it, on a map, with the reviews behind each ranking.

A Python pipeline turns raw reviews into rankings in PostgreSQL. A Spring Boot API and a Vue app with a Leaflet map read them. Everything runs in Docker.

This is a rebuild of a 2019 prototype ([hotspot2009/3162](https://github.com/hotspot2009/3162)).

## Docs

- [Architecture](docs/architecture.md): stack, pipeline stages, schema, API, open decisions
- [Build plan](docs/build-plan.md): the order to build in, and the check that proves each step is done
- [Domain model](docs/domain-model.md): what a review, opinion, mention, aspect and ranking mean, and the rules between them
- [API contract](docs/openapi.yaml): OpenAPI 3.0.3 spec the Spring Boot API implements and the Vue app builds against
- [Design system](DESIGN.md): colours, type, layout and components for the UI, from the reference UI in docs/ui-reference
- [3162 notebooks](docs/3162-notebooks.md): what each original notebook read and wrote
- [3162 study](docs/legacy-3162.md): how the prototype worked and what was wrong with it
- [Aspect extractor](docs/aspect-extractor.md): the original Java extractor's rules, and the Python port plan
- [punctuator2 security review](docs/punctuator2-security.md): risks in the punctuation model and how we use it safely
- [Ranking](docs/ranking.md): how stage s05 ranks hotels per aspect, three formulas compared with code
- [Further improvements](docs/furtherimprovements.md): work deliberately left out of the first build
