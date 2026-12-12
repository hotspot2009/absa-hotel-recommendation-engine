"""F01's A6 to A10 on the real sample with the real models, updated for F02's Bayesian ranking (F02's A1 to A5).
Slow: the first load parses every review.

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
from pipeline.stages import s01_fit_dataset, s05_rank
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
STATS_BY_NAME = """SELECT c.name, h.name, a.name, s.pos_sum, s.neg_sum, s.mentions, s.score_sq_sum
    FROM hotel_aspect_stats s
    JOIN hotels h ON h.id = s.hotel_id JOIN cities c ON c.id = h.city_id JOIN aspects a ON a.id = s.aspect_id
    ORDER BY 1, 2, 3"""
RECS_BY_NAME = """SELECT c.name, a.name, r.rank, h.name, r.score FROM recommendations r
    JOIN cities c ON c.id = r.city_id JOIN aspects a ON a.id = r.aspect_id JOIN hotels h ON h.id = r.hotel_id
    ORDER BY 1, 2, 3"""
PRIORS_BY_NAME = """SELECT c.name, a.name, p.prior, p.scope FROM pair_priors p
    JOIN cities c ON c.id = p.city_id JOIN aspects a ON a.id = p.aspect_id ORDER BY 1, 2"""
M = "SELECT m FROM ranking_params"


def snapshot(conn):
    """Every row of every table, ids included."""
    return {t: rows(conn, f"SELECT * FROM {t} ORDER BY 1, 2, 3") for t in TABLES if t != "pipeline_runs"}


def test_a9_incremental_load_equals_full_load(conn, models, state, tmp_path_factory):
    paths = split_sample(tmp_path_factory.mktemp("batches"))
    runner.ingest(conn, paths["batch1"], models)
    recs_after_1 = rows(conn, RECS_BY_NAME)

    m_after_1 = count(conn, M)
    assert m_after_1 is not None, "the first ingest into an empty database estimates m"

    runner.ingest(conn, paths["batch2"], models)
    assert count(conn, M) == m_after_1, "an ingest uses the stored m; only estimate-m changes it"
    touched_by_2 = {tuple(r) for r in rows(conn, """SELECT DISTINCT c.name, a.name FROM review_aspects ra
        JOIN reviews r ON r.id = ra.review_id JOIN hotels h ON h.id = ra.hotel_id
        JOIN cities c ON c.id = h.city_id JOIN aspects a ON a.id = ra.aspect_id
        JOIN ingest_batches b ON b.id = r.batch_id WHERE b.source_file LIKE '%batch2.csv'""")}
    touched_aspects = {a for _, a in touched_by_2}
    borrowing = {tuple(r) for r in rows(conn, """SELECT c.name, a.name FROM pair_priors p
        JOIN cities c ON c.id = p.city_id JOIN aspects a ON a.id = p.aspect_id WHERE p.scope = 'all_cities'""")}
    # A3: a pair is re-ranked when batch 2 touched it, or when it borrows the all-cities C of an aspect batch 2 touched.
    rerankable = touched_by_2 | {pair for pair in borrowing if pair[1] in touched_aspects}
    untouched_1 = [r for r in recs_after_1 if (r[0], r[1]) not in rerankable]
    untouched_2 = [r for r in rows(conn, RECS_BY_NAME) if (r[0], r[1]) not in rerankable]
    assert untouched_1 and untouched_1 == untouched_2, "A3: pairs batch 2 didn't touch must be unchanged"
    assert any(pair not in touched_by_2 for pair in rerankable), "batch 2 must move some borrowed C"
    assert count(conn, f"""SELECT count(*) FROM ({PRIORS_QUERY}) pr FULL JOIN pair_priors p
        USING (city_id, aspect_id) WHERE pr.prior IS DISTINCT FROM p.prior
        OR pr.scope IS DISTINCT FROM p.scope""") == 0, "A3: no pair may keep a stale C after batch 2"

    before = count(conn, "SELECT count(*) FROM reviews")
    runner.ingest(conn, paths["overlap"], models)
    assert count(conn, "SELECT count(*) FROM reviews") == before, "an overlapping batch adds 0 reviews"
    assert count(conn, "SELECT review_count FROM ingest_batches ORDER BY id DESC LIMIT 1") == 0

    runner.estimate(conn)
    incremental = rows(conn, STATS_BY_NAME), rows(conn, RECS_BY_NAME), rows(conn, PRIORS_BY_NAME), count(conn, M)

    conn.close()
    fresh = connect()
    with fresh.cursor() as cur:
        cur.execute("TRUNCATE " + ", ".join(TABLES) + " RESTART IDENTITY")
    fresh.commit()
    runner.ingest(fresh, SAMPLE, models)
    runner.estimate(fresh)
    full = rows(fresh, STATS_BY_NAME), rows(fresh, RECS_BY_NAME), rows(fresh, PRIORS_BY_NAME), count(fresh, M)
    fresh.close()
    assert len(full[0]) > 1000 and len(full[1]) > 1000
    assert incremental[0] == full[0], "hotel_aspect_stats differ between incremental and full load"
    assert incremental[3] == full[3], "m differs between incremental and full load"
    assert incremental[2] == full[2], "pair_priors differ between incremental and full load"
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
                          SUM(LEAST(sentiment, 0)) neg, SUM(sentiment) x FROM review_aspects GROUP BY 1, 2, 3),
             s AS (SELECT hotel_id, aspect_id, SUM(pos) pos, SUM(neg) neg, COUNT(*) mentions, SUM(x * x) sq
                   FROM m GROUP BY 1, 2)
        SELECT count(*) FROM s FULL JOIN hotel_aspect_stats t USING (hotel_id, aspect_id)
        WHERE s.pos IS DISTINCT FROM t.pos_sum OR s.neg IS DISTINCT FROM t.neg_sum
           OR s.mentions IS DISTINCT FROM t.mentions OR s.sq IS DISTINCT FROM t.score_sq_sum""")
    assert differing == 0
    assert count(loaded, """SELECT count(*) FROM aspects a LEFT JOIN (SELECT aspect_id, COUNT(DISTINCT
        (hotel_id, review_id)) c FROM review_aspects GROUP BY 1) n ON n.aspect_id = a.id
        WHERE a.mention_count IS DISTINCT FROM n.c""") == 0


# ranking.md, section 3: C per pair with the all-cities fallback, then the Bayesian score with the stored m.
PRIORS_QUERY = """
    WITH pair AS (SELECT h.city_id, s.aspect_id, SUM(s.pos_sum + s.neg_sum) total, SUM(s.mentions) n
                  FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id GROUP BY 1, 2),
         asp AS (SELECT aspect_id, SUM(pos_sum + neg_sum) total, SUM(mentions) n FROM hotel_aspect_stats GROUP BY 1)
    SELECT pair.city_id, pair.aspect_id,
           CASE WHEN pair.n >= {k} THEN pair.total / pair.n ELSE asp.total / asp.n END AS prior,
           CASE WHEN pair.n >= {k} THEN 'city' ELSE 'all_cities' END AS scope
    FROM pair JOIN asp USING (aspect_id)""".format(k=s05_rank.MIN_PAIR_MENTIONS)


def test_a8_rankings_equal_the_bayesian_query(loaded):
    differing = count(loaded, f"""
        WITH pr AS ({PRIORS_QUERY}),
             q AS (SELECT h.city_id, s.aspect_id, s.hotel_id,
                          (s.pos_sum + s.neg_sum + (SELECT m FROM ranking_params) * pr.prior)
                              / (s.mentions + (SELECT m FROM ranking_params)) AS score, h.name
                   FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id
                   JOIN pr ON pr.city_id = h.city_id AND pr.aspect_id = s.aspect_id WHERE s.mentions >= 1),
             qr AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY city_id, aspect_id
                                                 ORDER BY score DESC, name, hotel_id) AS rank FROM q)
        SELECT count(*) FROM qr FULL JOIN recommendations r USING (city_id, aspect_id, rank)
        WHERE qr.hotel_id IS DISTINCT FROM r.hotel_id OR qr.score IS DISTINCT FROM r.score""")
    assert differing == 0
    assert count(loaded, f"""SELECT count(*) FROM ({PRIORS_QUERY}) pr FULL JOIN pair_priors p
        USING (city_id, aspect_id) WHERE pr.prior IS DISTINCT FROM p.prior
        OR pr.scope IS DISTINCT FROM p.scope""") == 0, "every pair's stored C must be the current one"
    assert count(loaded, """SELECT count(*) FROM (SELECT city_id, aspect_id, MAX(rank) m, COUNT(*) n
        FROM recommendations GROUP BY 1, 2) x WHERE m <> n""") == 0, "ranks must run 1..n with no gaps"


@pytest.mark.parametrize("from_stage", ["s03", "s04"])
def test_a10_rebuild_after_ingest_changes_nothing(loaded, models, from_stage):
    before = snapshot(loaded)
    fks_before = count(loaded, "SELECT count(*) FROM pg_constraint WHERE contype = 'f'"
                               " AND connamespace = 'public'::regnamespace")
    reader = connect()
    seen = []

    def read_during_rebuild():
        seen.append(rows(reader, "SELECT * FROM recommendations ORDER BY 1, 2, 3"))

    models.extractor.on_call = read_during_rebuild
    try:
        if from_stage == "s04":
            # No extractor call to hook into: read once from inside s04, while staging is being filled.
            original = runner.s04_build_database.run

            def s04_then_read(*args, **kwargs):
                read_during_rebuild()
                return original(*args, **kwargs)
            runner.s04_build_database.run = s04_then_read
        try:
            runner.rebuild(loaded, models, from_stage)
        finally:
            if from_stage == "s04":
                runner.s04_build_database.run = original
    finally:
        models.extractor.on_call = None
    assert seen and all(s == before["recommendations"] for s in seen), "reads during rebuild see old data"

    after = snapshot(loaded)
    for table in before:
        assert before[table] == after[table], f"{table} changed in a rebuild straight after an ingest"
    assert count(loaded, "SELECT count(*) FROM pg_constraint WHERE contype = 'f'"
                         " AND connamespace = 'public'::regnamespace") == fks_before == 15
    assert count(loaded, "SELECT count(*) FROM pg_tables WHERE tablename LIKE '%%\\_next'") == 0
    for table in ("aspects", "review_aspects"):
        assert count(loaded, f"SELECT nextval(pg_get_serial_sequence('{table}', 'id'))"
                             f" = (SELECT MAX(id) + 1 FROM {table})")
    reader.close()
