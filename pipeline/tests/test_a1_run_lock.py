"""A1: one run at a time, and a crashed run is marked failed by the next one."""
import os
import signal
import subprocess
import sys
import time

import pytest

from pipeline.db import RunInProgress, connect, pipeline_run
from pipeline.tests.conftest import SAMPLE, count


def test_second_run_is_refused_names_the_first_and_writes_nothing(conn):
    holder = connect()
    with pipeline_run(holder, "ingest") as first_id:
        with pytest.raises(RunInProgress, match=f"run {first_id} \\(ingest"):
            with pipeline_run(conn, "rebuild"):
                pytest.fail("the second run must not start")
        assert count(conn, "SELECT count(*) FROM pipeline_runs") == 1
    holder.close()


def test_cli_refuses_while_a_run_holds_the_lock(conn):
    holder = connect()
    with pipeline_run(holder, "rebuild") as first_id:
        result = subprocess.run([sys.executable, "-m", "pipeline", "ingest", str(SAMPLE)],
                                capture_output=True, text=True, timeout=300)
        assert result.returncode == 1, result.stdout + result.stderr
        assert f"run {first_id} (rebuild" in result.stderr
        for table in ("ingest_batches", "reviews", "hotels", "cities"):
            assert count(conn, f"SELECT count(*) FROM {table}") == 0
        assert count(conn, "SELECT count(*) FROM pipeline_runs") == 1
    holder.close()


def test_killed_run_is_marked_failed_by_the_next_run(conn):
    child = subprocess.Popen([sys.executable, "-c", (
        "import time\n"
        "from pipeline.db import connect, pipeline_run\n"
        "with pipeline_run(connect(), 'ingest'):\n"
        "    print('locked', flush=True)\n"
        "    time.sleep(600)\n")], stdout=subprocess.PIPE, text=True)
    assert child.stdout.readline().strip() == "locked"
    os.kill(child.pid, signal.SIGKILL)
    child.wait(timeout=30)
    killed_id = count(conn, "SELECT id FROM pipeline_runs WHERE status = 'running'")

    for _ in range(50):  # the server notices the dropped connection and frees the lock
        try:
            with pipeline_run(conn, "rebuild"):
                pass
            break
        except RunInProgress:
            time.sleep(0.2)
    assert count(conn, "SELECT status FROM pipeline_runs WHERE id = %s", killed_id) == "failed"
    assert count(conn, "SELECT count(*) FROM pipeline_runs WHERE status = 'running'") == 0
