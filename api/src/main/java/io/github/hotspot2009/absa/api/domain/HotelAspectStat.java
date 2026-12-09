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
@Table(name = "hotel_aspect_stats")
@IdClass(HotelAspectStat.Key.class)
public class HotelAspectStat {
    @Id
    @Column(name = "hotel_id")
    private Long hotelId;
    @Id
    @Column(name = "aspect_id")
    private Long aspectId;
    @Column(name = "pos_sum", precision = 14, scale = 4)
    private BigDecimal posSum;
    @Column(name = "neg_sum", precision = 14, scale = 4)
    private BigDecimal negSum;
    private Integer mentions;

    protected HotelAspectStat() {
    }

    public record Key(Long hotelId, Long aspectId) implements Serializable {
    }

    public Long getHotelId() { return hotelId; }
    public Long getAspectId() { return aspectId; }
    public BigDecimal getPosSum() { return posSum; }
    public BigDecimal getNegSum() { return negSum; }
    public Integer getMentions() { return mentions; }
}
