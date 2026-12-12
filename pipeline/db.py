"""Database connection, the run lock and pipeline_runs (architecture.md, "One run at a time")."""
import os
from contextlib import contextmanager
from dataclasses import dataclass

import psycopg

# Fixed advisory-lock key shared by every ingest and rebuild. 0x41425341 is "ABSA" in ASCII.
LOCK_KEY = 0x41425341


def connect() -> psycopg.Connection:
    # An empty conninfo makes libpq read PGHOST, PGUSER, PGPASSWORD and PGDATABASE.
    return psycopg.connect(os.environ.get("DATABASE_URL", ""))


@dataclass(frozen=True)
class Tables:
    """The tables s03 to s05 write. A rebuild points them at the *_next staging copies.
    The order matters to the swap: aspects first, because the others reference it."""
    aspects: str = "aspects"
    review_aspects: str = "review_aspects"
    hotel_aspect_stats: str = "hotel_aspect_stats"
    recommendations: str = "recommendations"
    pair_priors: str = "pair_priors"


LIVE = Tables()
STAGING = Tables(*(f"{name}_next" for name in LIVE.__dict__.values()))


class RunInProgress(Exception):
    def __init__(self, run):
        self.run = run
        if run:
            run_id, kind, started_at = run
            detail = f"run {run_id} ({kind}, started {started_at:%Y-%m-%d %H:%M:%S %Z})"
        else:
            detail = "a run that has not written its pipeline_runs row yet"
        super().__init__(f"Another pipeline run holds the lock: {detail}. Nothing was changed.")


@contextmanager
def pipeline_run(conn: psycopg.Connection, kind: str):
    """Hold the advisory lock for the whole run and record it in pipeline_runs.

    The lock belongs to this connection's session, so it is released when the connection
    closes, whether the run finishes or crashes.
    """
    with conn.cursor() as cur:
        cur.execute("SELECT pg_try_advisory_lock(%s)", (LOCK_KEY,))
        if not cur.fetchone()[0]:
            cur.execute("SELECT id, kind, started_at FROM pipeline_runs"
                        " WHERE status = 'running' ORDER BY id DESC LIMIT 1")
            run = cur.fetchone()
            conn.rollback()
            raise RunInProgress(run)
        # Holding the lock proves nothing else is running, so a 'running' row is a crashed run.
        cur.execute("UPDATE pipeline_runs SET status = 'failed', finished_at = now()"
                    " WHERE status = 'running' RETURNING id")
        for (stale_id,) in cur.fetchall():
            print(f"marked crashed run {stale_id} as failed")
        cur.execute("INSERT INTO pipeline_runs (kind, git_commit) VALUES (%s, %s) RETURNING id",
                    (kind, os.environ.get("GIT_COMMIT") or None))
        run_id = cur.fetchone()[0]
    conn.commit()
    try:
        yield run_id
    except BaseException:
        conn.rollback()
        _finish(conn, run_id, "failed")
        raise
    else:
        _finish(conn, run_id, "succeeded")
    finally:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_unlock(%s)", (LOCK_KEY,))
        conn.commit()


def _finish(conn, run_id, status):
    with conn.cursor() as cur:
        cur.execute("UPDATE pipeline_runs SET status = %s, finished_at = now() WHERE id = %s",
                    (status, run_id))
    conn.commit()


def set_run_batch(conn, run_id, batch_id):
    with conn.cursor() as cur:
        cur.execute("UPDATE pipeline_runs SET batch_id = %s WHERE id = %s", (batch_id, run_id))
    conn.commit()
