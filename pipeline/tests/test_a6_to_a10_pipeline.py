"""A6 to A10 on the real sample with the real models. Slow: the first load parses every review.

The tests run in file order and share one database: A9's two batches, then a fresh full load,
which A6 to A8 and A10 then inspect. The models are wrapped in a text-keyed cache, so each review
is punctuated and parsed once; that changes no output, only how often the same work is redone.

With ABSA_SEED_DB set (for example to the dev database "absa" after a real ingest), the caches start
from the punctuation and the (opinion, aspect) pairs that run's real models produced, in their stored
order, and the models load only for a text the seed lacks. One parse of the sample takes about
2.5 hours on a laptop CPU, which is the only reason for the seed.
"""
import os
import csv
from pathlib import Path

import pytest

from pipeline import runner
from pipeline.db import connect
from pipeline.stages import s01_fit_dataset
from pipeline.tests.conftest import SAMPLE, TABLES, count

BATCH_1_DATES = {"7/29/2017", "7/30/2017", "7/31/2017", "8/1/2017"}
BATCH_2_DATES = {"8/2/2017", "8/3/2017"}


class CachedPunctuator:
    def __init__(self, make_real):
        self.make_real, self.real, self.cache = make_real, None, {}

    def punctuate_many(self, texts):
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache]
        if todo:
            self.real = self.real or self.make_real()
            self.cache.update(zip(todo, self.real.punctuate_many(todo)))
        return [self.cache[t] for t in texts]


class CachedExtractor:
    def __init__(self, make_real):
        self.make_real, self.real, self.cache, self.on_call = make_real, None, {}, None

    def extract_many(self, texts):
        if self.on_call:
            self.on_call()
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache]
        if todo:
            self.real = self.real or self.make_real()
            self.cache.update(zip(todo, self.real.extract_many(todo)))
        return [list(self.cache[t]) for t in texts]


def seed(punctuator, extractor, dbname):
    """Start the caches from a database a real ingest filled: reviews at stage 5 and their opinions."""
    import psycopg
    from pipeline.stages.s02_clean_reviews import repair_apostrophes

    with psycopg.connect(dbname=dbname) as c, c.cursor() as cur:
        cur.execute("SELECT id, text, clean_text FROM reviews WHERE stage = 5")
        reviews = cur.fetchall()
        cur.execute("SELECT ra.review_id, ra.opinion, a.name FROM review_aspects ra"
                    " JOIN aspects a ON a.id = ra.aspect_id ORDER BY ra.id")
        pairs = {}
        for review_id, opinion, aspect in cur.fetchall():
            pairs.setdefault(review_id, []).append((opinion, aspect))
    for review_id, text, clean in reviews:
        punctuator.cache[repair_apostrophes(text)] = clean
        extractor.cache[clean] = pairs.get(review_id, [])
    return len(reviews)


@pytest.fixture(scope="module")
def models():
    from pipeline.extract.extractor import AspectExtractor
    from pipeline.punctuate import Punctuator
    punctuator, extractor = CachedPunctuator(Punctuator), CachedExtractor(AspectExtractor)
    if os.environ.get("ABSA_SEED_DB"):
        print(f"seeded {seed(punctuator, extractor, os.environ['ABSA_SEED_DB'])} reviews from {os.environ['ABSA_SEED_DB']}")
    return runner.Models(punctuator, extractor)


@pytest.fixture(scope="module")
def state():
    return {}


def split_sample(tmp: Path):
    with open(SAMPLE, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header, rows = reader.fieldnames, list(reader)
    paths = {}
    for name, dates in (("batch1", BATCH_1_DATES), ("batch2", BATCH_2_DATES)):
        paths[name] = tmp / f"{name}.csv"
        with open(paths[name], "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, header)
            w.writeheader()
            w.writerows(r for r in rows if r["Review_Date"].strip() in dates)
    # same rows as part of batch 2, in reverse order: a different file overlapping an earlier batch
    paths["overlap"] = tmp / "overlap.csv"
    with open(paths["overlap"], "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, header)
        w.writeheader()
        w.writerows(reversed([r for r in rows if r["Review_Date"].strip() == "8/3/2017"]))
    return paths


def rows(conn, query):
    with conn.cursor() as cur:
        cur.execute(query)
        result = cur.fetchall()
    conn.rollback()
    return result


# Stats and rankings by name, so databases loaded in a different order compare equal.
STATS_BY_NAME = """SELECT c.name, h.name, a.name, s.pos_sum, s.neg_sum, s.mentions FROM hotel_aspect_stats s
    JOIN hotels h ON h.id = s.hotel_id JOIN cities c ON c.id = h.city_id JOIN aspects a ON a.id = s.aspect_id
    ORDER BY 1, 2, 3"""
RECS_BY_NAME = """SELECT c.name, a.name, r.rank, h.name, r.score FROM recommendations r
    JOIN cities c ON c.id = r.city_id JOIN aspects a ON a.id = r.aspect_id JOIN hotels h ON h.id = r.hotel_id
    ORDER BY 1, 2, 3"""


def snapshot(conn):
    """Every row of every table, ids included."""
    return {t: rows(conn, f"SELECT * FROM {t} ORDER BY 1, 2, 3") for t in TABLES if t != "pipeline_runs"}


def test_a9_incremental_load_equals_full_load(conn, models, state, tmp_path_factory):
    paths = split_sample(tmp_path_factory.mktemp("batches"))
    runner.ingest(conn, paths["batch1"], models)
    recs_after_1 = rows(conn, RECS_BY_NAME)

    runner.ingest(conn, paths["batch2"], models)
    touched_by_2 = {tuple(r) for r in rows(conn, """SELECT DISTINCT c.name, a.name FROM review_aspects ra
        JOIN reviews r ON r.id = ra.review_id JOIN hotels h ON h.id = ra.hotel_id
        JOIN cities c ON c.id = h.city_id JOIN aspects a ON a.id = ra.aspect_id
        JOIN ingest_batches b ON b.id = r.batch_id WHERE b.source_file LIKE '%batch2.csv'""")}
    untouched_1 = [r for r in recs_after_1 if (r[0], r[1]) not in touched_by_2]
    untouched_2 = [r for r in rows(conn, RECS_BY_NAME) if (r[0], r[1]) not in touched_by_2]
    assert untouched_1 and untouched_1 == untouched_2, "A8: pairs batch 2 didn't touch must be unchanged"

    before = count(conn, "SELECT count(*) FROM reviews")
    runner.ingest(conn, paths["overlap"], models)
    assert count(conn, "SELECT count(*) FROM reviews") == before, "an overlapping batch adds 0 reviews"
    assert count(conn, "SELECT review_count FROM ingest_batches ORDER BY id DESC LIMIT 1") == 0

    incremental = rows(conn, STATS_BY_NAME), rows(conn, RECS_BY_NAME)

    conn.close()
    fresh = connect()
    with fresh.cursor() as cur:
        cur.execute("TRUNCATE " + ", ".join(TABLES) + " RESTART IDENTITY")
    fresh.commit()
    runner.ingest(fresh, SAMPLE, models)
    full = rows(fresh, STATS_BY_NAME), rows(fresh, RECS_BY_NAME)
    fresh.close()
    assert len(full[0]) > 1000 and len(full[1]) > 1000
    assert incremental[0] == full[0], "hotel_aspect_stats differ between incremental and full load"
    assert incremental[1] == full[1], "recommendations differ between incremental and full load"
    state["full_loaded"] = True


@pytest.fixture
def loaded(state):
    if not state.get("full_loaded"):
        pytest.skip("needs the full load from the A9 test")
    c = connect()
    yield c
    c.close()


def test_a6_every_review_extracted_every_aspect_from_an_opinion(loaded):
    assert count(loaded, "SELECT count(*) FROM reviews") == 10043
    assert count(loaded, "SELECT count(*) FROM reviews WHERE stage <> 5 OR clean_text IS NULL") == 0
    assert count(loaded, "SELECT count(*) FROM review_aspects") > 10000
    assert count(loaded, "SELECT count(*) FROM aspects a WHERE NOT EXISTS"
                         " (SELECT 1 FROM review_aspects ra WHERE ra.aspect_id = a.id)") == 0
    assert count(loaded, "SELECT count(*) FROM review_aspects ra JOIN reviews r ON r.id = ra.review_id"
                         " WHERE ra.hotel_id <> r.hotel_id") == 0


def test_a7_stats_equal_a_from_scratch_group_by(loaded):
    differing = count(loaded, """
        WITH m AS (SELECT hotel_id, aspect_id, review_id, SUM(GREATEST(sentiment, 0)) pos,
                          SUM(LEAST(sentiment, 0)) neg FROM review_aspects GROUP BY 1, 2, 3),
             s AS (SELECT hotel_id, aspect_id, SUM(pos) pos, SUM(neg) neg, COUNT(*) mentions FROM m GROUP BY 1, 2)
        SELECT count(*) FROM s FULL JOIN hotel_aspect_stats t USING (hotel_id, aspect_id)
        WHERE s.pos IS DISTINCT FROM t.pos_sum OR s.neg IS DISTINCT FROM t.neg_sum
           OR s.mentions IS DISTINCT FROM t.mentions""")
    assert differing == 0
    assert count(loaded, """SELECT count(*) FROM aspects a LEFT JOIN (SELECT aspect_id, COUNT(DISTINCT
        (hotel_id, review_id)) c FROM review_aspects GROUP BY 1) n ON n.aspect_id = a.id
        WHERE a.mention_count IS DISTINCT FROM n.c""") == 0


def test_a8_rankings_equal_the_plain_average_query(loaded):
    differing = count(loaded, """
        WITH q AS (SELECT h.city_id, s.aspect_id, s.hotel_id, (s.pos_sum + s.neg_sum) / s.mentions AS score,
                          ROW_NUMBER() OVER (PARTITION BY h.city_id, s.aspect_id
                              ORDER BY (s.pos_sum + s.neg_sum) / s.mentions DESC, h.name, h.id) AS rank
                   FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id WHERE s.mentions >= 1)
        SELECT count(*) FROM q FULL JOIN recommendations r USING (city_id, aspect_id, rank)
        WHERE q.hotel_id IS DISTINCT FROM r.hotel_id OR q.score IS DISTINCT FROM r.score""")
    assert differing == 0
    assert count(loaded, """SELECT count(*) FROM (SELECT city_id, aspect_id, MAX(rank) m, COUNT(*) n
        FROM recommendations GROUP BY 1, 2) x WHERE m <> n""") == 0, "ranks must run 1..n with no gaps"


def test_a10_rebuild_after_ingest_changes_nothing(loaded, models):
    before = snapshot(loaded)
    fks_before = count(loaded, "SELECT count(*) FROM pg_constraint WHERE contype = 'f'"
                               " AND connamespace = 'public'::regnamespace")
    reader = connect()
    seen = []

    def read_during_rebuild():
        seen.append(rows(reader, "SELECT * FROM recommendations ORDER BY 1, 2, 3"))

    models.extractor.on_call = read_during_rebuild
    try:
        runner.rebuild(loaded, models)
    finally:
        models.extractor.on_call = None
    assert seen and all(s == before["recommendations"] for s in seen), "reads during rebuild see old data"

    after = snapshot(loaded)
    for table in before:
        assert before[table] == after[table], f"{table} changed in a rebuild straight after an ingest"
    assert count(loaded, "SELECT count(*) FROM pg_constraint WHERE contype = 'f'"
                         " AND connamespace = 'public'::regnamespace") == fks_before == 13
    assert count(loaded, "SELECT count(*) FROM pg_tables WHERE tablename LIKE '%%\\_next'") == 0
    for table in ("aspects", "review_aspects"):
        assert count(loaded, f"SELECT nextval(pg_get_serial_sequence('{table}', 'id'))"
                             f" = (SELECT MAX(id) + 1 FROM {table})")
    reader.close()
