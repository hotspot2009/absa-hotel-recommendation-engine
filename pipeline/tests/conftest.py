"""Database fixtures. Integration tests run only when PGDATABASE names a test database (absa_test),
which Flyway migrates from db/migrations; every test starts from empty tables."""
import os
from pathlib import Path

import pytest

SAMPLE = Path("data/raw/Hotel_Reviews_Sample.csv")
TABLES = ("recommendations", "pair_priors", "ranking_params", "hotel_aspect_stats", "review_aspects", "aspects",
          "reviews", "hotels", "cities", "pipeline_runs", "ingest_batches")


def _db_or_skip():
    if not os.environ.get("PGDATABASE", "").endswith("_test"):
        pytest.skip("set PGDATABASE to a *_test database to run database tests")


@pytest.fixture
def conn():
    _db_or_skip()
    from pipeline.db import connect

    c = connect()
    with c.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS aspects_next, review_aspects_next, hotel_aspect_stats_next,"
                    " recommendations_next, pair_priors_next")
        cur.execute("TRUNCATE " + ", ".join(TABLES) + " RESTART IDENTITY")
    c.commit()
    yield c
    c.close()


def count(conn, sql, *params):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        value = cur.fetchone()[0]
    conn.rollback()
    return value
