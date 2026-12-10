"""The 9 apostrophe repairs from the base project's notebook 02 (build-plan A4)."""
import pytest

from pipeline.stages.s02_clean_reviews import repair_apostrophes


@pytest.mark.parametrize("raw, repaired", [
    ("the hotel s location", "the hotel's location"),
    ("I didn t like it", "I didn't like it"),
    ("I d stay again", "I'd stay again"),
    ("we ll be back", "we'll be back"),
    ("I m happy", "I'm happy"),
    ("a cup o tea", "a cup'o tea"),
    ("they re friendly", "they're friendly"),
    ("we ve stayed", "we've stayed"),
    ("y all", "'y all"),
])
def test_each_suffix(raw, repaired):
    assert repair_apostrophes(raw) == repaired


def test_only_whole_tokens_are_repaired_and_spaces_collapse():
    assert repair_apostrophes("  sss  tea   s ") == "sss tea's"
