"""s05 rank: plain average per hotel and aspect, (pos_sum + neg_sum) / mentions (ranking.md, section 2).

Only the (city, aspect) pairs a batch touched are re-ranked, and each pair is replaced in the same
transaction, so the API never sees half a ranking (domain rule 11).

Ties are broken by hotel name, then id. Names are unique within a city, so the order doesn't depend on
the order hotels were first loaded in, and an incremental load ranks exactly like a full one (A9).
"""
from psycopg import sql

from ..db import LIVE, Tables

MIN_MENTIONS = 1  # open decision 1: no minimum yet


def run(conn, tables: Tables = LIVE, all_pairs: bool = False) -> int:
    ra, stats, recs = (sql.Identifier(t) for t in (tables.review_aspects, tables.hotel_aspect_stats,
                                                    tables.recommendations))
    with conn.cursor() as cur:
        cur.execute("CREATE TEMP TABLE touched (city_id bigint, aspect_id bigint, PRIMARY KEY (city_id, aspect_id))"
                    " ON COMMIT DROP")
        if all_pairs:
            cur.execute(sql.SQL("INSERT INTO touched SELECT DISTINCT h.city_id, s.aspect_id FROM {} s"
                                " JOIN hotels h ON h.id = s.hotel_id").format(stats))
        else:
            cur.execute(sql.SQL("INSERT INTO touched SELECT DISTINCT h.city_id, ra.aspect_id FROM {} ra"
                                " JOIN reviews r ON r.id = ra.review_id JOIN hotels h ON h.id = ra.hotel_id"
                                " WHERE r.stage = 4").format(ra))
        touched = cur.rowcount
        cur.execute(sql.SQL("DELETE FROM {} x USING touched t WHERE x.city_id = t.city_id"
                            " AND x.aspect_id = t.aspect_id").format(recs))
        cur.execute(sql.SQL("""
            INSERT INTO {recs} (city_id, aspect_id, rank, hotel_id, score)
            SELECT h.city_id, s.aspect_id,
                   ROW_NUMBER() OVER (PARTITION BY h.city_id, s.aspect_id
                                      ORDER BY (s.pos_sum + s.neg_sum) / s.mentions DESC, h.name, h.id),
                   s.hotel_id, (s.pos_sum + s.neg_sum) / s.mentions
            FROM {stats} s
            JOIN hotels h ON h.id = s.hotel_id
            JOIN touched t ON t.city_id = h.city_id AND t.aspect_id = s.aspect_id
            WHERE s.mentions >= %s
        """).format(recs=recs, stats=stats), (MIN_MENTIONS,))
        if tables == LIVE and not all_pairs:
            cur.execute("UPDATE reviews SET stage = 5 WHERE stage = 4")
    conn.commit()
    return touched
