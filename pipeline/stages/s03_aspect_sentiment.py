"""s03 aspect sentiment: extract (opinion, aspect) pairs, score each opinion with VADER, and insert an
aspect the first time the extractor finds it (base project notebook 03; domain rules 7 and 8)."""
import ctypes
import gc
from decimal import Decimal

from psycopg import sql

from ..db import LIVE, Tables

CHUNK = 200


def release_memory() -> str:
    """Give freed heap back to the OS and report resident memory, printed per chunk. The parser's batch
    settings (extract/extractor.py) are what keep the peak down; this keeps the figure honest between chunks."""
    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError:  # not glibc (e.g. a dev machine outside Docker)
        return ""
    with open("/proc/self/status") as f:
        rss = next((line.split()[1] for line in f if line.startswith("VmRSS:")), "0")
    return f", {int(rss) // 1024} MB resident"


def vader():
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer()


def opinion_score(analyser, opinion: str) -> Decimal:
    """notebook 03 word_sentiment: VADER's compound score, which NLTK rounds to 4 decimals."""
    return Decimal(str(analyser.polarity_scores(opinion)["compound"])).quantize(Decimal("0.0001"))


def run(conn, extractor, analyser, tables: Tables = LIVE, all_reviews: bool = False) -> int:
    """Extract from every review at stage 2 (or every review, for a rebuild). Commits per chunk.
    Live runs move reviews to stage 3; a rebuild leaves stages alone and writes staging tables."""
    aspects, review_aspects = sql.Identifier(tables.aspects), sql.Identifier(tables.review_aspects)
    known = {}
    with conn.cursor() as cur:
        cur.execute(sql.SQL("SELECT name, id FROM {}").format(aspects))
        known = dict(cur.fetchall())

    done, last_id = 0, 0
    where = sql.SQL("") if all_reviews else sql.SQL(" AND stage = 2")
    while True:
        with conn.cursor() as cur:
            cur.execute(sql.SQL("SELECT id, hotel_id, batch_id, clean_text FROM reviews WHERE id > %s{}"
                                " ORDER BY id LIMIT %s").format(where), (last_id, CHUNK))
            batch = cur.fetchall()
            if not batch:
                return done
            all_pairs = extractor.extract_many([row[3] or "" for row in batch])
            rows = []
            for (review_id, hotel_id, batch_id, _), pairs in zip(batch, all_pairs):
                for opinion, aspect in pairs:
                    if aspect not in known:
                        cur.execute(sql.SQL("INSERT INTO {} (name, first_batch_id) VALUES (%s, %s) RETURNING id")
                                    .format(aspects), (aspect, batch_id))
                        known[aspect] = cur.fetchone()[0]
                    rows.append((review_id, hotel_id, known[aspect], opinion, opinion_score(analyser, opinion)))
            if rows:
                cur.executemany(sql.SQL("INSERT INTO {} (review_id, hotel_id, aspect_id, opinion, sentiment)"
                                        " VALUES (%s, %s, %s, %s, %s)").format(review_aspects), rows)
            if tables == LIVE and not all_reviews:
                cur.execute("UPDATE reviews SET stage = 3 WHERE id = ANY(%s)", ([r[0] for r in batch],))
        conn.commit()
        done += len(batch)
        last_id = batch[-1][0]
        print(f"  s03: {done} reviews extracted{release_memory()}", flush=True)
