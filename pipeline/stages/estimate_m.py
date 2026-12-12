"""estimate-m: how many imaginary mentions at the typical score C every hotel starts with (ranking.md, section 3).

For each aspect with enough mentions, m = noise / signal: noise is how much one hotel's reviews disagree with each
other, signal is how much hotels really differ. One m is used for every aspect: the median of those estimates
(build-plan F02, decision 1). The arithmetic is Decimal, so the same sums always give the same m.
"""
from dataclasses import dataclass
from decimal import Decimal, getcontext, ROUND_HALF_UP
from math import ceil

from psycopg import sql

from ..db import LIVE, Tables

MIN_ASPECT_MENTIONS = 200  # an aspect's estimate counts only above this many mentions across all cities
DEFAULT_M = Decimal("10.00")  # used when no aspect qualifies, as in a nearly empty database
getcontext().prec = 50


@dataclass(frozen=True)
class HotelStats:
    """One hotel's sums for one aspect: hotel_aspect_stats without the ids."""
    score_sum: Decimal  # pos_sum + neg_sum
    score_sq_sum: Decimal
    mentions: int


def aspect_m(rows: list[HotelStats]) -> Decimal | None:
    """ranking.md's estimate_m for one aspect. None when the data can't support an estimate."""
    multi = [r for r in rows if r.mentions >= 2]
    dof = sum(r.mentions - 1 for r in multi)
    if not rows or dof == 0:
        return None
    # pooled within-hotel variance, from sums only: sum((x - mean)^2) = sum_sq - sum^2 / n
    noise = sum((r.score_sq_sum - r.score_sum * r.score_sum / r.mentions for r in multi), Decimal(0)) / dof
    averages = [r.score_sum / r.mentions for r in rows]
    mean = sum(averages, Decimal(0)) / len(averages)
    spread = sum(((a - mean) ** 2 for a in averages), Decimal(0)) / len(averages)  # population variance
    signal = spread - sum((noise / r.mentions for r in rows), Decimal(0)) / len(rows)
    if noise <= 0 or signal <= 0:
        return None  # identical reviews, or hotels that look identical at this sample size
    return noise / signal


def median_m(by_aspect: dict[str, list[HotelStats]]) -> tuple[Decimal, int]:
    """The median of the qualifying aspects' estimates, rounded to 2 decimals, and how many went into it.
    For an even count it takes the lower middle value (Postgres's percentile_disc), so m is one of the estimates."""
    estimates = sorted(m for rows in by_aspect.values()
                       if sum(r.mentions for r in rows) >= MIN_ASPECT_MENTIONS
                       and (m := aspect_m(rows)) is not None)
    if not estimates:
        return DEFAULT_M, 0
    middle = estimates[ceil(len(estimates) / 2) - 1]
    return middle.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), len(estimates)


def load(conn, tables: Tables = LIVE) -> dict[str, list[HotelStats]]:
    with conn.cursor() as cur:
        cur.execute(sql.SQL("SELECT a.name, s.pos_sum + s.neg_sum, s.score_sq_sum, s.mentions FROM {} s"
                            " JOIN {} a ON a.id = s.aspect_id WHERE s.mentions > 0")
                    .format(sql.Identifier(tables.hotel_aspect_stats), sql.Identifier(tables.aspects)))
        by_aspect: dict[str, list[HotelStats]] = {}
        for name, total, sq, n in cur.fetchall():
            by_aspect.setdefault(name, []).append(HotelStats(total, sq, n))
    return by_aspect


def store(conn, m: Decimal, aspects_used: int) -> None:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO ranking_params (id, m, aspects_used) VALUES (1, %s, %s)"
                    " ON CONFLICT (id) DO UPDATE SET m = EXCLUDED.m, aspects_used = EXCLUDED.aspects_used,"
                    " estimated_at = now()", (m, aspects_used))


def stored(conn) -> Decimal | None:
    with conn.cursor() as cur:
        cur.execute("SELECT m FROM ranking_params WHERE id = 1")
        row = cur.fetchone()
    return row[0] if row else None


def run(conn, tables: Tables = LIVE) -> tuple[Decimal, int]:
    """Estimate m from the given stats and store it. The caller commits, so m lands with the ranking it drives."""
    m, used = median_m(load(conn, tables))
    store(conn, m, used)
    return m, used


def ensure(conn, tables: Tables = LIVE) -> Decimal:
    """The stored m, estimated first if none is stored yet (the first ingest into an empty database)."""
    m = stored(conn)
    if m is None:
        m, used = run(conn, tables)
        print(f"estimate-m: no m stored yet, estimated {m} from {used} aspects")
    return m
