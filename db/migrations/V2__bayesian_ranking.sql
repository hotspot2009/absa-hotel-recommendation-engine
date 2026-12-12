-- Bolt F02: the Bayesian average (docs/research/ranking.md, section 3).
-- score = (pos_sum + neg_sum + m * C) / (mentions + m), with m from ranking_params and C from pair_priors.
-- This migration writes no data: `pipeline rebuild --from s04` fills score_sq_sum, and s05 fills pair_priors.

-- The sum of each mention's score squared. Only estimate-m reads it, to measure how much reviews of
-- the same hotel disagree. Squares of 4-decimal scores have 8 decimals, so the sum stays exact.
ALTER TABLE hotel_aspect_stats ADD COLUMN score_sq_sum numeric(18, 8) NOT NULL DEFAULT 0;

-- One row: the m every ranking uses. It changes only when `pipeline estimate-m` runs.
CREATE TABLE ranking_params (
    id           smallint     PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    m            numeric(8, 2) NOT NULL CHECK (m > 0),
    estimated_at timestamptz  NOT NULL DEFAULT now(),
    aspects_used integer      NOT NULL  -- aspects whose estimate went into the median; 0 means the default m
);

-- The typical score C each ranked (city, aspect) pair is pulled toward. scope says whether C came from the
-- pair itself or, for a pair with too few mentions, from the aspect across all cities. Written by s05 in the
-- same transaction as the pair's ranking; the API reads cityAverage from here.
CREATE TABLE pair_priors (
    city_id   bigint  NOT NULL REFERENCES cities (id),
    aspect_id bigint  NOT NULL REFERENCES aspects (id),
    prior     numeric NOT NULL,
    scope     text    NOT NULL CHECK (scope IN ('city', 'all_cities')),
    PRIMARY KEY (city_id, aspect_id)
);

ALTER TABLE pipeline_runs DROP CONSTRAINT pipeline_runs_kind_check;
ALTER TABLE pipeline_runs ADD CONSTRAINT pipeline_runs_kind_check CHECK (kind IN ('ingest', 'rebuild', 'estimate-m'));
