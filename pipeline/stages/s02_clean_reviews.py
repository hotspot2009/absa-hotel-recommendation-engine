"""s02 clean reviews: restore apostrophes as the base project's notebook 02 did, then punctuate with the local model."""

# notebook 02 adjust_para: the dataset split contractions into separate tokens ("it s", "don t").
APOSTROPHE_TOKENS = {"s": "'s", "t": "'t", "d": "'d", "ll": "'ll", "m": "'m",
                     "o": "'o", "re": "'re", "ve": "'ve", "y": "'y"}
CHUNK = 500


def repair_apostrophes(text: str) -> str:
    tokens = [APOSTROPHE_TOKENS.get(t, t) for t in text.split()]
    return " ".join(tokens).replace(" '", "'")


def run(conn, punctuator, all_reviews: bool = False) -> int:
    """Clean every review at stage 1 (or every review, for `rebuild --from s02`). Commits per chunk."""
    done = 0
    last_id = 0
    while True:
        with conn.cursor() as cur:
            cur.execute("SELECT id, text FROM reviews WHERE id > %s" + ("" if all_reviews else " AND stage = 1")
                        + " ORDER BY id LIMIT %s", (last_id, CHUNK))
            batch = cur.fetchall()
            if not batch:
                return done
            cleaned = punctuator.punctuate_many([repair_apostrophes(text) for _, text in batch])
            rows = [(text, review_id) for text, (review_id, _) in zip(cleaned, batch)]
            cur.executemany("UPDATE reviews SET clean_text = %s, stage = GREATEST(stage, 2) WHERE id = %s", rows)
        conn.commit()
        done += len(batch)
        last_id = batch[-1][0]
        print(f"  s02: {done} reviews cleaned", flush=True)
