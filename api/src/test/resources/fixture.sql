-- B2 fixture: 2 cities, 15 hotels, 6 aspects. Stats and rankings are computed here with the pipeline's
-- own s04/s05 arithmetic, so they always agree with the opinions above them (domain rule 9).
INSERT INTO ingest_batches (id, source_file, file_sha256) VALUES (1, 'fixture.csv', repeat('f', 64));

INSERT INTO cities (id, name, lat, lng) VALUES
    (1, 'London, United Kingdom', 51.51, -0.13),
    (2, 'Paris, France', 48.86, 2.35);

-- London hotels 1 to 12; hotel 4 has no coordinates. Paris hotels 13 to 15.
INSERT INTO hotels (id, name, address, city_id, avg_score, lat, lng)
SELECT g, 'London Hotel ' || lpad(g::text, 2, '0'), g || ' Test Street London United Kingdom', 1, 8.0,
       CASE WHEN g = 4 THEN NULL ELSE 51.5 + g / 1000.0 END,
       CASE WHEN g = 4 THEN NULL ELSE -0.1 - g / 1000.0 END
FROM generate_series(1, 12) g;
INSERT INTO hotels (id, name, address, city_id, avg_score, lat, lng)
SELECT g, 'Paris Hotel ' || g, g || ' Rue de Test Paris France', 2, 7.5, 48.85 + g / 1000.0, 2.35 FROM generate_series(13, 15) g;

INSERT INTO aspects (id, name, first_batch_id) VALUES
    (1, 'room', 1), (2, 'staff', 1), (3, 'location', 1), (4, 'breakfast', 1), (5, 'bed', 1), (6, 'wifi', 1);

INSERT INTO reviews (id, batch_id, hotel_id, text, clean_text, polarity_label, review_date, reviewer_score, content_hash, stage)
SELECT g, 1, g, 'room text ' || g, 'The room was fine ' || g || '.', 'praise', DATE '2017-08-01', 8.0,
       md5('room' || g) || md5('r' || g), 5
FROM generate_series(1, 12) g;
-- One room opinion per London hotel: hotel g scores 0.9 - 0.1 g, so hotel 9 scores exactly 0.
INSERT INTO review_aspects (review_id, hotel_id, aspect_id, opinion, sentiment)
SELECT g, g, 1, 'fine', 0.9 - g * 0.1 FROM generate_series(1, 12) g;

-- Hotel 1 gets more reviews: room, staff, location and breakfast reach 2+ mentions, bed has 1.
INSERT INTO reviews (id, batch_id, hotel_id, text, clean_text, polarity_label, review_date, reviewer_score, content_hash, stage) VALUES
    (101, 1, 1, 'Great room and friendly staff', 'Great room and friendly staff.', 'praise', DATE '2017-08-02', 9.0, md5('101') || md5('x101'), 5),
    (102, 1, 1, 'Spacious room very friendly staff bad breakfast', 'Spacious room, very friendly staff, bad breakfast.', 'complaint', DATE '2017-08-02', 7.0, md5('102') || md5('x102'), 5),
    (103, 1, 1, 'Lovely location cold breakfast', 'Lovely location, cold breakfast.', 'complaint', DATE '2017-08-02', 6.5, md5('103') || md5('x103'), 5),
    (104, 1, 1, 'Good location comfortable bed', 'Good location, comfortable bed.', 'praise', DATE '2017-08-03', 8.5, md5('104') || md5('x104'), 5),
    (105, 1, 1, 'Dirty room', 'Dirty room.', 'complaint', DATE '2017-08-03', 5.0, md5('105') || md5('x105'), 5);
INSERT INTO review_aspects (review_id, hotel_id, aspect_id, opinion, sentiment) VALUES
    (101, 1, 1, 'great', 0.6249), (101, 1, 2, 'friendly', 0.4939),
    (102, 1, 1, 'spacious', 0.4000), (102, 1, 2, 'very friendly', 0.5413), (102, 1, 4, 'bad', -0.5423),
    (103, 1, 3, 'lovely', 0.5859), (103, 1, 4, 'cold', -0.3000),
    (104, 1, 3, 'good', 0.4404), (104, 1, 5, 'comfortable', 0.5106),
    (105, 1, 1, 'dirty', -0.4404);

-- Paris: wifi is mentioned only here, so it's a known aspect with no London ranking.
INSERT INTO reviews (id, batch_id, hotel_id, text, clean_text, polarity_label, review_date, reviewer_score, content_hash, stage)
SELECT 200 + g, 1, g, 'Fast wifi', 'Fast wifi, nice room.', 'praise', DATE '2017-08-01', 8.0, md5('p' || g) || md5('w' || g), 5
FROM generate_series(13, 15) g;
INSERT INTO review_aspects (review_id, hotel_id, aspect_id, opinion, sentiment)
SELECT 200 + g, g, 6, 'fast', 0.1 * (g - 12) FROM generate_series(13, 15) g;
INSERT INTO review_aspects (review_id, hotel_id, aspect_id, opinion, sentiment)
SELECT 200 + g, g, 1, 'nice', 0.4215 FROM generate_series(13, 15) g;

-- s04
INSERT INTO hotel_aspect_stats (hotel_id, aspect_id, pos_sum, neg_sum, mentions, score_sq_sum)
SELECT hotel_id, aspect_id, SUM(pos), SUM(neg), COUNT(*), SUM(x * x) FROM (
    SELECT hotel_id, aspect_id, review_id, SUM(GREATEST(sentiment, 0)) AS pos, SUM(LEAST(sentiment, 0)) AS neg,
           SUM(sentiment) AS x
    FROM review_aspects GROUP BY hotel_id, aspect_id, review_id) m
GROUP BY hotel_id, aspect_id;
UPDATE aspects a SET mention_count = n.c
FROM (SELECT aspect_id, COUNT(DISTINCT review_id) AS c FROM review_aspects GROUP BY aspect_id) n WHERE a.id = n.aspect_id;

-- s05, with m fixed at 2 for easy hand checks. Every pair here has under 30 mentions, so each borrows C from its
-- aspect across all cities (scope all_cities), as s05_rank.py does below MIN_PAIR_MENTIONS.
INSERT INTO ranking_params (id, m, aspects_used) VALUES (1, 2.00, 0);

INSERT INTO pair_priors (city_id, aspect_id, prior, scope)
SELECT pair.city_id, pair.aspect_id,
       CASE WHEN pair.n >= 30 THEN pair.total / pair.n ELSE asp.total / asp.n END,
       CASE WHEN pair.n >= 30 THEN 'city' ELSE 'all_cities' END
FROM (SELECT h.city_id, s.aspect_id, SUM(s.pos_sum + s.neg_sum) AS total, SUM(s.mentions) AS n
      FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id GROUP BY 1, 2) pair
JOIN (SELECT aspect_id, SUM(pos_sum + neg_sum) AS total, SUM(mentions) AS n FROM hotel_aspect_stats GROUP BY 1) asp
  USING (aspect_id);

INSERT INTO recommendations (city_id, aspect_id, rank, hotel_id, score)
SELECT b.city_id, b.aspect_id,
       ROW_NUMBER() OVER (PARTITION BY b.city_id, b.aspect_id ORDER BY b.score DESC, b.name, b.hotel_id),
       b.hotel_id, b.score
FROM (SELECT h.city_id, s.aspect_id, s.hotel_id, h.name,
             (s.pos_sum + s.neg_sum + 2.00 * p.prior) / (s.mentions + 2.00) AS score
      FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id
      JOIN pair_priors p ON p.city_id = h.city_id AND p.aspect_id = s.aspect_id
      WHERE s.mentions >= 1) b;
