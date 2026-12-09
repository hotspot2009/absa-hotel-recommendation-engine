package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.IdClass;
import jakarta.persistence.Table;
import java.io.Serializable;
import java.math.BigDecimal;
import org.hibernate.annotations.Immutable;

@Entity
@Immutable
@Table(name = "recommendations")
@IdClass(Recommendation.Key.class)
public class Recommendation {
    @Id
    @Column(name = "city_id")
    private Long cityId;
    @Id
    @Column(name = "aspect_id")
    private Long aspectId;
    @Id
    @Column(name = "rank")
    private Integer rank;
    @Column(name = "hotel_id")
    private Long hotelId;
    private BigDecimal score;

    protected Recommendation() {
    }

    public record Key(Long cityId, Long aspectId, Integer rank) implements Serializable {
    }

    public Long getCityId() { return cityId; }
    public Long getAspectId() { return aspectId; }
    public Integer getRank() { return rank; }
    public Long getHotelId() { return hotelId; }
    public BigDecimal getScore() { return score; }
}
