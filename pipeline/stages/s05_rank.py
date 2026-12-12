"""s05 rank: the Bayesian average per hotel and aspect (ranking.md, section 3; build-plan F02).

    score = (pos_sum + neg_sum + m * C) / (mentions + m)

m is the one stored in ranking_params (estimate_m.py). C is the pair's typical score: the city's mention scores
for the aspect divided by its mentions, or, when the city has fewer than MIN_PAIR_MENTIONS, the same across all
cities. C goes into pair_priors in the same transaction as the ranking, so the API reads the C that was used.

Only the (city, aspect) pairs a batch touched are re-ranked, plus every pair of a touched aspect that borrows the
all-cities C, because that C just moved. Each pair is replaced in the same transaction, so the API never sees
half a ranking (domain rule 11).

Ties are broken by hotel name, then id. Names are unique within a city, so the order doesn't depend on
the order hotels were first loaded in, and an incremental load ranks exactly like a full one (A5).
"""
from psycopg import sql

from ..db import LIVE, Tables
from . import estimate_m

MIN_MENTIONS = 1  # open decision 1: no minimum yet
MIN_PAIR_MENTIONS = 30  # below this, a pair borrows C from the aspect across all cities


def run(conn, tables: Tables = LIVE, all_pairs: bool = False) -> int:
    ra, stats, recs, priors = (sql.Identifier(t) for t in (tables.review_aspects, tables.hotel_aspect_stats,
                                                            tables.recommendations, tables.pair_priors))
    m = estimate_m.ensure(conn, tables)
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
            # Pairs of a touched aspect that borrow its all-cities C: that C changed with this batch.
            cur.execute(sql.SQL("""
                INSERT INTO touched
                SELECT h.city_id, s.aspect_id FROM {stats} s JOIN hotels h ON h.id = s.hotel_id
                WHERE s.aspect_id IN (SELECT aspect_id FROM touched)
                GROUP BY h.city_id, s.aspect_id HAVING SUM(s.mentions) < %s
                ON CONFLICT DO NOTHING
            """).format(stats=stats), (MIN_PAIR_MENTIONS,))
        cur.execute("SELECT count(*) FROM touched")
        touched = cur.fetchone()[0]

        cur.execute(sql.SQL("DELETE FROM {} x USING touched t WHERE x.city_id = t.city_id"
                            " AND x.aspect_id = t.aspect_id").format(priors))
        cur.execute(sql.SQL("""
            INSERT INTO {priors} (city_id, aspect_id, prior, scope)
            SELECT t.city_id, t.aspect_id,
                   CASE WHEN pair.n >= %(min_pair)s THEN pair.total / pair.n ELSE asp.total / asp.n END,
                   CASE WHEN pair.n >= %(min_pair)s THEN 'city' ELSE 'all_cities' END
            FROM touched t
            JOIN (SELECT h.city_id, s.aspect_id, SUM(s.pos_sum + s.neg_sum) AS total, SUM(s.mentions) AS n
                  FROM {stats} s JOIN hotels h ON h.id = s.hotel_id GROUP BY 1, 2) pair
              ON pair.city_id = t.city_id AND pair.aspect_id = t.aspect_id
            JOIN (SELECT aspect_id, SUM(pos_sum + neg_sum) AS total, SUM(mentions) AS n
                  FROM {stats} GROUP BY 1) asp
              ON asp.aspect_id = t.aspect_id
            WHERE pair.n > 0
        """).format(priors=priors, stats=stats), {"min_pair": MIN_PAIR_MENTIONS})

        cur.execute(sql.SQL("DELETE FROM {} x USING touched t WHERE x.city_id = t.city_id"
                            " AND x.aspect_id = t.aspect_id").format(recs))
        cur.execute(sql.SQL("""
            INSERT INTO {recs} (city_id, aspect_id, rank, hotel_id, score)
            SELECT b.city_id, b.aspect_id,
                   ROW_NUMBER() OVER (PARTITION BY b.city_id, b.aspect_id ORDER BY b.score DESC, b.name, b.hotel_id),
                   b.hotel_id, b.score
            FROM (
              SELECT h.city_id, s.aspect_id, s.hotel_id, h.name,
                     (s.pos_sum + s.neg_sum + %(m)s * p.prior) / (s.mentions + %(m)s) AS score
              FROM {stats} s
              JOIN hotels h ON h.id = s.hotel_id
              JOIN touched t ON t.city_id = h.city_id AND t.aspect_id = s.aspect_id
              JOIN {priors} p ON p.city_id = h.city_id AND p.aspect_id = s.aspect_id
              WHERE s.mentions >= %(min_mentions)s
            ) b
        """).format(recs=recs, stats=stats, priors=priors), {"m": m, "min_mentions": MIN_MENTIONS})
        if tables == LIVE and not all_pairs:
            cur.execute("UPDATE reviews SET stage = 5 WHERE stage = 4")
    conn.commit()
    return touched
