"""s01 fit dataset: register the batch, split each row into a praise and a complaint review,
and add new cities and hotels (base project notebook 01; architecture.md, "How a batch flows through")."""
import csv
import hashlib
import json
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path

HALVES = (("Positive_Review", "praise"), ("Negative_Review", "complaint"))
EMPTY_HALVES = {"No Negative", "No Positive", ""}
# notebook 01 city_identifier: the city is read from the last word of the address.
CITY_BY_COUNTRY = {
    "Kingdom": "London, United Kingdom",
    "Austria": "Vienna, Austria",
    "Netherlands": "Amsterdam, Netherlands",
    "France": "Paris, France",
    "Spain": "Barcelona, Spain",
    "Italy": "Milan, Italy",
}
COORDINATES_FILE = Path(os.environ.get("ABSA_HOTEL_INFO", "data/raw/Adjusted_Hotel_Info.csv"))


class AlreadyIngested(Exception):
    pass


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def city_of(address: str) -> str:
    last = address.split()[-1] if address.split() else ""
    if last not in CITY_BY_COUNTRY:
        raise ValueError(f"Can't tell the city from the address {address!r}: "
                         f"its last word {last!r} isn't one of {sorted(CITY_BY_COUNTRY)}.")
    return CITY_BY_COUNTRY[last]


def content_hash(header, row, polarity_label) -> str:
    """The whole source row plus which half: identical short texts stay separate reviews."""
    payload = json.dumps([row.get(h, "") for h in header], ensure_ascii=False) + "\x1f" + polarity_label
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _coordinate(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _fallback_coordinates(path: Path):
    """Hand-fixed coordinates from the base project, keyed by (hotel name, address)."""
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8", newline="") as f:
        return {(r["Hotel"].strip(), r["Address"].strip()): (_coordinate(r["Latitude"]), _coordinate(r["Longitude"]))
                for r in csv.DictReader(f)}


def find_batch(conn, sha):
    """(batch_id, unfinished review count) for a file already registered, else None."""
    with conn.cursor() as cur:
        cur.execute("SELECT b.id, count(r.id) FILTER (WHERE r.stage < 5) FROM ingest_batches b"
                    " LEFT JOIN reviews r ON r.batch_id = b.id WHERE b.file_sha256 = %s GROUP BY b.id", (sha,))
        return cur.fetchone()


def run(conn, path: Path):
    """Load one batch file in a single transaction. Returns (batch_id, reviews_added)."""
    sha = file_sha256(path)
    if find_batch(conn, sha):
        raise AlreadyIngested(f"{path} was already ingested (SHA-256 {sha[:12]}...).")

    fallback = _fallback_coordinates(COORDINATES_FILE)
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        rows = [r for r in reader if any((v or "").strip() for v in r.values())]

    cities, hotels, touched_cities = {}, {}, set()
    added = 0
    with conn.cursor() as cur:
        cur.execute("INSERT INTO ingest_batches (source_file, file_sha256) VALUES (%s, %s) RETURNING id",
                    (str(path), sha))
        batch_id = cur.fetchone()[0]

        for row in rows:
            address = row["Hotel_Address"].strip()
            city = city_of(address)
            if city not in cities:
                cur.execute("INSERT INTO cities (name) VALUES (%s) ON CONFLICT (name) DO NOTHING", (city,))
                cur.execute("SELECT id FROM cities WHERE name = %s", (city,))
                cities[city] = cur.fetchone()[0]
            city_id = cities[city]

            name = row["Hotel_Name"].strip()
            if (name, city_id) not in hotels:
                lat, lng = _coordinate(row.get("lat")), _coordinate(row.get("lng"))
                if lat is None or lng is None:
                    lat, lng = fallback.get((name, address), (None, None))
                cur.execute(
                    "INSERT INTO hotels (name, address, city_id, avg_score, lat, lng) VALUES (%s, %s, %s, %s, %s, %s)"
                    " ON CONFLICT (name, city_id) DO NOTHING RETURNING id",
                    (name, address, city_id, Decimal(row["Average_Score"]), lat, lng))
                created = cur.fetchone()
                if created:
                    touched_cities.add(city_id)
                else:
                    cur.execute("SELECT id FROM hotels WHERE name = %s AND city_id = %s", (name, city_id))
                hotels[(name, city_id)] = created[0] if created else cur.fetchone()[0]
            hotel_id = hotels[(name, city_id)]

            review_date = datetime.strptime(row["Review_Date"].strip(), "%m/%d/%Y").date()
            score = Decimal(row["Reviewer_Score"])
            for column, label in HALVES:
                text = row[column].strip()
                if text in EMPTY_HALVES:
                    continue
                cur.execute(
                    "INSERT INTO reviews (batch_id, hotel_id, text, polarity_label, review_date, reviewer_score,"
                    " content_hash, stage) VALUES (%s, %s, %s, %s, %s, %s, %s, 1)"
                    " ON CONFLICT (content_hash) DO NOTHING",
                    (batch_id, hotel_id, text, label, review_date, score, content_hash(header, row, label)))
                added += cur.rowcount

        if touched_cities:
            # A city's centre is the average of its hotels that have coordinates (domain rule 2).
            cur.execute("UPDATE cities c SET lat = s.lat, lng = s.lng FROM ("
                        "  SELECT city_id, avg(lat) AS lat, avg(lng) AS lng FROM hotels"
                        "  WHERE lat IS NOT NULL AND lng IS NOT NULL GROUP BY city_id) s"
                        " WHERE c.id = s.city_id AND c.id = ANY(%s)", (list(touched_cities),))
        cur.execute("UPDATE ingest_batches SET review_count = %s WHERE id = %s", (added, batch_id))
    conn.commit()
    return batch_id, added
