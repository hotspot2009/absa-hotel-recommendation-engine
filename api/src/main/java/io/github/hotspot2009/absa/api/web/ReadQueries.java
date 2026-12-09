package io.github.hotspot2009.absa.api.web;

import io.github.hotspot2009.absa.api.web.Dtos.AspectCount;
import io.github.hotspot2009.absa.api.web.Dtos.AspectScore;
import io.github.hotspot2009.absa.api.web.Dtos.BestReview;
import io.github.hotspot2009.absa.api.web.Dtos.CityDto;
import io.github.hotspot2009.absa.api.web.Dtos.HotelSummary;
import io.github.hotspot2009.absa.api.web.Dtos.RecommendationRow;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/** The aggregate reads. Scores are plain averages, (pos_sum + neg_sum) / mentions (ranking.md, section 2). */
@Repository
public class ReadQueries {
    static final int PAGE_SIZE = 10;
    private final JdbcClient jdbc;

    public ReadQueries(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public List<CityDto> cities() {
        return jdbc.sql("""
                SELECT c.id, c.name, c.lat, c.lng, COUNT(h.id) AS hotel_count
                FROM cities c LEFT JOIN hotels h ON h.city_id = c.id
                GROUP BY c.id ORDER BY c.name""")
                .query((rs, n) -> new CityDto(rs.getLong("id"), rs.getString("name"), dbl(rs, "lat"),
                        dbl(rs, "lng"), rs.getInt("hotel_count")))
                .list();
    }

    public List<AspectCount> aspects() {
        return jdbc.sql("SELECT name, mention_count FROM aspects WHERE mention_count >= 1"
                        + " ORDER BY mention_count DESC, name")
                .query((rs, n) -> new AspectCount(rs.getString(1), rs.getLong(2))).list();
    }

    public List<AspectCount> aspectsInCity(long cityId) {
        return jdbc.sql("""
                SELECT a.name, SUM(s.mentions) AS mentions
                FROM hotel_aspect_stats s JOIN hotels h ON h.id = s.hotel_id JOIN aspects a ON a.id = s.aspect_id
                WHERE h.city_id = :city
                GROUP BY a.name HAVING SUM(s.mentions) >= 1 ORDER BY mentions DESC, a.name""")
                .param("city", cityId)
                .query((rs, n) -> new AspectCount(rs.getString(1), rs.getLong(2))).list();
    }

    public record RankingSummary(long total, Double cityAverage) {
    }

    /** total and the city average: the mean of the ranked hotels' scores, null when none is ranked. */
    public RankingSummary ranking(long cityId, long aspectId) {
        return jdbc.sql("SELECT COUNT(*), AVG(score) FROM recommendations WHERE city_id = :city AND aspect_id = :aspect")
                .param("city", cityId).param("aspect", aspectId)
                .query((rs, n) -> new RankingSummary(rs.getLong(1), dbl(rs, 2))).single();
    }

    public List<RecommendationRow> page(long cityId, long aspectId, int page) {
        return jdbc.sql("""
                SELECT r.rank, r.score, s.mentions, h.id, h.name, h.address, h.lat, h.lng
                FROM recommendations r
                JOIN hotels h ON h.id = r.hotel_id
                JOIN hotel_aspect_stats s ON s.hotel_id = r.hotel_id AND s.aspect_id = r.aspect_id
                WHERE r.city_id = :city AND r.aspect_id = :aspect AND r.rank BETWEEN :first AND :last
                ORDER BY r.rank""")
                .param("city", cityId).param("aspect", aspectId)
                .param("first", (page - 1) * PAGE_SIZE + 1).param("last", page * PAGE_SIZE)
                .query((rs, n) -> new RecommendationRow(rs.getInt("rank"), rs.getDouble("score"),
                        rs.getInt("mentions"), new HotelSummary(rs.getLong("id"), rs.getString("name"),
                        rs.getString("address"), dbl(rs, "lat"), dbl(rs, "lng"))))
                .list();
    }

    public record Stat(double score, int mentions) {
    }

    public Optional<Stat> hotelAspect(long hotelId, long aspectId) {
        return jdbc.sql("SELECT (pos_sum + neg_sum) / mentions, mentions FROM hotel_aspect_stats"
                        + " WHERE hotel_id = :hotel AND aspect_id = :aspect AND mentions >= 1")
                .param("hotel", hotelId).param("aspect", aspectId)
                .query((rs, n) -> new Stat(rs.getDouble(1), rs.getInt(2))).optional();
    }

    /** The hotel's aspects with at least 2 mentions, best first (ascending=false) or worst first. */
    public List<AspectScore> rankedAspects(long hotelId, boolean ascending, int limit) {
        String order = ascending ? "ASC" : "DESC";
        return jdbc.sql("SELECT a.name, (s.pos_sum + s.neg_sum) / s.mentions AS score, s.mentions"
                        + " FROM hotel_aspect_stats s JOIN aspects a ON a.id = s.aspect_id"
                        + " WHERE s.hotel_id = :hotel AND s.mentions >= 2"
                        + " ORDER BY score " + order + ", a.name LIMIT :limit")
                .param("hotel", hotelId).param("limit", limit)
                .query((rs, n) -> new AspectScore(rs.getString(1), rs.getDouble(2), rs.getInt(3))).list();
    }

    /** architecture.md, "Best reviews come from a query, not a table". */
    public List<BestReview> bestReviews(long hotelId, long aspectId) {
        return jdbc.sql("""
                SELECT r.id, COALESCE(r.clean_text, r.text), s.score
                FROM (
                  SELECT review_id, SUM(GREATEST(sentiment, 0)) AS score
                  FROM review_aspects
                  WHERE hotel_id = :hotel AND aspect_id = :aspect
                  GROUP BY review_id
                  ORDER BY score DESC, review_id
                  LIMIT 3
                ) s
                JOIN reviews r ON r.id = s.review_id
                ORDER BY s.score DESC, r.id""")
                .param("hotel", hotelId).param("aspect", aspectId)
                .query((rs, n) -> new BestReview(rs.getLong(1), rs.getString(2), rs.getDouble(3))).list();
    }

    private static Double dbl(ResultSet rs, String column) throws SQLException {
        double v = rs.getDouble(column);
        return rs.wasNull() ? null : v;
    }

    private static Double dbl(ResultSet rs, int column) throws SQLException {
        double v = rs.getDouble(column);
        return rs.wasNull() ? null : v;
    }
}
