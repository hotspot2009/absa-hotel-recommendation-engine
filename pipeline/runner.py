"""ingest, rebuild and estimate-m, each under the run lock (architecture.md)."""
from pathlib import Path

from psycopg import sql

from . import modelcheck
from .db import LIVE, STAGING, pipeline_run, set_run_batch
from .stages import (estimate_m, s01_fit_dataset, s02_clean_reviews, s03_aspect_sentiment, s04_build_database,
                     s05_rank)


class Models:
    """Loaded on first use: the parser takes a while, and tests can swap in fakes."""

    def __init__(self, punctuator=None, extractor=None, analyser=None):
        self._punctuator, self._extractor, self._analyser = punctuator, extractor, analyser

    @property
    def punctuator(self):
        if self._punctuator is None:
            from .punctuate import Punctuator
            self._punctuator = Punctuator()
        return self._punctuator

    @property
    def extractor(self):
        if self._extractor is None:
            from .extract.extractor import AspectExtractor
            self._extractor = AspectExtractor()
        return self._extractor

    @property
    def analyser(self):
        if self._analyser is None:
            self._analyser = s03_aspect_sentiment.vader()
        return self._analyser


def verify_models():
    """Checked before the run starts, so a bad model file changes nothing (A11)."""
    modelcheck.verify("punctuator/")
    modelcheck.verify("stanza/")


def _stages_2_to_5(conn, models):
    print(f"s02: {s02_clean_reviews.run(conn, models.punctuator)} reviews cleaned")
    print(f"s03: {s03_aspect_sentiment.run(conn, models.extractor, models.analyser)} reviews extracted")
    print(f"s04: {s04_build_database.run(conn)} hotel and aspect pairs updated")
    print(f"s05: {s05_rank.run(conn)} city and aspect rankings replaced")


def ingest(conn, path: Path, models: Models):
    existing = s01_fit_dataset.find_batch(conn, s01_fit_dataset.file_sha256(path))
    conn.rollback()
    if existing and not existing[1]:
        raise s01_fit_dataset.AlreadyIngested(f"{path} was already ingested as batch {existing[0]}.")
    with pipeline_run(conn, "ingest") as run_id:
        sha = s01_fit_dataset.file_sha256(path)
        existing = s01_fit_dataset.find_batch(conn, sha)
        if existing and existing[1]:
            batch_id = existing[0]
            print(f"s01: {path} is batch {batch_id}, which stopped part-way; resuming {existing[1]} reviews")
        else:
            batch_id, added = s01_fit_dataset.run(conn, path)  # refuses a finished batch
            print(f"s01: batch {batch_id}, {added} reviews added")
        set_run_batch(conn, run_id, batch_id)
        _stages_2_to_5(conn, models)
        return run_id


class NotReadyForS04(ValueError):
    pass


def rebuild(conn, models: Models, from_stage: str = "s03"):
    """Recompute every score into staging tables, then swap them in.

    From s03 (the default) or s02, every review is parsed again. From s04, the stored opinions are kept as they
    are and only the stats and rankings are recomputed, which is what a scoring change needs."""
    if from_stage == "s04":
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM reviews WHERE stage < 3")
            waiting = cur.fetchone()[0]
        conn.rollback()
        if waiting:
            raise NotReadyForS04(f"{waiting} reviews haven't been through s03 yet, so a rebuild from s04 would"
                                 " skip them. Resume their ingest, or run rebuild --from s03.")
    with pipeline_run(conn, "rebuild") as run_id:
        if from_stage == "s02":
            print(f"s02: {s02_clean_reviews.run(conn, models.punctuator, all_reviews=True)} reviews re-punctuated")
        elif from_stage == "s03":
            # Reviews loaded by a run that died before s02 have no clean text yet.
            print(f"s02: {s02_clean_reviews.run(conn, models.punctuator)} uncleaned reviews cleaned")

        with conn.cursor() as cur:
            for live, staging in zip(LIVE.__dict__.values(), STAGING.__dict__.values()):
                cur.execute(sql.SQL("DROP TABLE IF EXISTS {}").format(sql.Identifier(staging)))
                cur.execute(sql.SQL("CREATE TABLE {} (LIKE {} INCLUDING ALL)")
                            .format(sql.Identifier(staging), sql.Identifier(live)))
        conn.commit()

        if from_stage == "s04":
            with conn.cursor() as cur:
                # mention_count is rebuilt by s04's increments, so the copies start from 0.
                cur.execute(sql.SQL("INSERT INTO {} (id, name, mention_count, first_batch_id)"
                                    " SELECT id, name, 0, first_batch_id FROM {}").format(
                    sql.Identifier(STAGING.aspects), sql.Identifier(LIVE.aspects)))
                cur.execute(sql.SQL("INSERT INTO {} SELECT * FROM {}").format(
                    sql.Identifier(STAGING.review_aspects), sql.Identifier(LIVE.review_aspects)))
            conn.commit()
            print("s03: kept the stored opinions; copied them into staging")
        else:
            print(f"s03: {s03_aspect_sentiment.run(conn, models.extractor, models.analyser, STAGING, all_reviews=True)}"
                  " reviews extracted into staging")
        print(f"s04: {s04_build_database.run(conn, STAGING, all_reviews=True)} hotel and aspect pairs in staging")
        print(f"s05: {s05_rank.run(conn, STAGING, all_pairs=True)} rankings in staging")
        swap(conn)
        print("swapped the rebuilt tables in")
        return run_id


def swap(conn):
    """Copy staging rows into the live tables in one transaction, keeping ids, then reset sequences.
    Rows are copied rather than tables renamed: LIKE copies no foreign keys (architecture.md)."""
    live = list(LIVE.__dict__.values())
    with conn.cursor() as cur:
        cur.execute(sql.SQL("TRUNCATE {}").format(sql.SQL(", ").join(map(sql.Identifier, live))))
        for name in live:  # aspects first: the others reference it
            cur.execute(sql.SQL("INSERT INTO {} SELECT * FROM {}")
                        .format(sql.Identifier(name), sql.Identifier(name + "_next")))
        for name in (LIVE.aspects, LIVE.review_aspects):
            cur.execute(sql.SQL("SELECT setval(pg_get_serial_sequence(%s, 'id'), COALESCE(MAX(id), 1),"
                                " MAX(id) IS NOT NULL) FROM {}").format(sql.Identifier(name)), (name,))
        cur.execute("UPDATE reviews SET stage = 5 WHERE stage <> 5")
        for name in live:
            cur.execute(sql.SQL("DROP TABLE {}").format(sql.Identifier(name + "_next")))
    conn.commit()


def estimate(conn):
    """pipeline estimate-m: estimate m from the current stats, then re-rank every pair with it."""
    with pipeline_run(conn, "estimate-m") as run_id:
        m, used = estimate_m.run(conn)
        print(f"estimate-m: m = {m}, the median of {used} aspects' estimates" if used
              else f"estimate-m: no aspect has enough mentions; using the default m = {m}")
        print(f"s05: {s05_rank.run(conn, all_pairs=True)} city and aspect rankings replaced")
        return run_id
