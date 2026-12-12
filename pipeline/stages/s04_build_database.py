"""s04 build database: add new mentions into hotel_aspect_stats and aspects.mention_count as increments.

One mention is one review's opinions about one aspect, taken together (domain-model.md). Positive
opinion scores go into pos_sum and negative ones into neg_sum; a zero adds to neither, as in notebook 03.
score_sq_sum adds each mention's score squared; estimate-m needs it to measure how much a hotel's reviews disagree.
"""
from psycopg import sql

from ..db import LIVE, Tables

MENTIONS = """
    SELECT ra.hotel_id, ra.aspect_id, ra.review_id,
           SUM(GREATEST(ra.sentiment, 0)) AS pos, SUM(LEAST(ra.sentiment, 0)) AS neg, SUM(ra.sentiment) AS x
    FROM {review_aspects} ra JOIN reviews r ON r.id = ra.review_id
    {where}
    GROUP BY ra.hotel_id, ra.aspect_id, ra.review_id
"""


def run(conn, tables: Tables = LIVE, all_reviews: bool = False) -> int:
    """Live: count the opinions of reviews at stage 3, then move them to stage 4. Rebuild: count every
    opinion in the staging tables, which start empty, so the same increments give from-scratch totals."""
    names = {f: sql.Identifier(getattr(tables, f)) for f in ("review_aspects", "hotel_aspect_stats", "aspects")}
    mentions = sql.SQL(MENTIONS).format(review_aspects=names["review_aspects"],
                                        where=sql.SQL("") if all_reviews else sql.SQL("WHERE r.stage = 3"))
    with conn.cursor() as cur:
        cur.execute(sql.SQL("""
            INSERT INTO {stats} AS t (hotel_id, aspect_id, pos_sum, neg_sum, mentions, score_sq_sum)
            SELECT hotel_id, aspect_id, SUM(pos), SUM(neg), COUNT(*), SUM(x * x) FROM ({mentions}) m
            GROUP BY hotel_id, aspect_id
            ON CONFLICT (hotel_id, aspect_id) DO UPDATE SET
                pos_sum = t.pos_sum + EXCLUDED.pos_sum,
                neg_sum = t.neg_sum + EXCLUDED.neg_sum,
                mentions = t.mentions + EXCLUDED.mentions,
                score_sq_sum = t.score_sq_sum + EXCLUDED.score_sq_sum
        """).format(stats=names["hotel_aspect_stats"], mentions=mentions))
        pairs = cur.rowcount
        cur.execute(sql.SQL("""
            UPDATE {aspects} a SET mention_count = a.mention_count + n.c
            FROM (SELECT aspect_id, COUNT(*) AS c FROM ({mentions}) m GROUP BY aspect_id) n
            WHERE a.id = n.aspect_id
        """).format(aspects=names["aspects"], mentions=mentions))
        if tables == LIVE and not all_reviews:
            cur.execute("UPDATE reviews SET stage = 4 WHERE stage = 3")
    conn.commit()
    return pairs
