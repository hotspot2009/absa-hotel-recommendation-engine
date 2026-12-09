"""A2: s01 on the sample gives the counts measured in build-plan.md, and the same file is refused."""
import pytest

from pipeline.stages import s01_fit_dataset
from pipeline.tests.conftest import SAMPLE, count


def test_sample_counts_and_refusal(conn):
    batch_id, added = s01_fit_dataset.run(conn, SAMPLE)
    assert added == 10043
    assert count(conn, "SELECT count(*) FROM reviews") == 10043
    assert count(conn, "SELECT review_count FROM ingest_batches WHERE id = %s", batch_id) == 10043
    assert count(conn, "SELECT count(*) FROM hotels") == 1154
    assert count(conn, "SELECT count(*) FROM cities") == 6
    assert count(conn, "SELECT count(*) FROM hotels WHERE lat IS NOT NULL AND lng IS NOT NULL") == 1154
    assert count(conn, "SELECT count(*) FROM hotels WHERE name = 'Hotel Regina'") == 2
    assert count(conn, "SELECT count(*) FROM cities WHERE lat IS NULL OR lng IS NULL") == 0
    assert count(conn, "SELECT count(*) FROM reviews WHERE text IN ('No Negative', 'No Positive', '')") == 0
    assert count(conn, "SELECT count(*) FROM reviews WHERE stage <> 1") == 0
    # identical short texts from different reviewers stay separate reviews
    assert count(conn, "SELECT count(*) FROM reviews WHERE text = 'Nothing'") > 200

    with pytest.raises(s01_fit_dataset.AlreadyIngested):
        s01_fit_dataset.run(conn, SAMPLE)
    assert count(conn, "SELECT count(*) FROM reviews") == 10043
    assert count(conn, "SELECT count(*) FROM ingest_batches") == 1
