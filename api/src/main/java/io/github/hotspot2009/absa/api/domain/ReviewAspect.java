package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import org.hibernate.annotations.Immutable;

/** One opinion about one aspect, found in one review. */
@Entity
@Immutable
@Table(name = "review_aspects")
public class ReviewAspect {
    @Id
    private Long id;
    @ManyToOne(optional = false)
    @JoinColumn(name = "review_id")
    private Review review;
    @ManyToOne(optional = false)
    @JoinColumn(name = "hotel_id")
    private Hotel hotel;
    @ManyToOne(optional = false)
    @JoinColumn(name = "aspect_id")
    private Aspect aspect;
    private String opinion;
    @Column(precision = 5, scale = 4)
    private BigDecimal sentiment;

    protected ReviewAspect() {
    }

    public Long getId() { return id; }
    public Review getReview() { return review; }
    public Hotel getHotel() { return hotel; }
    public Aspect getAspect() { return aspect; }
    public String getOpinion() { return opinion; }
    public BigDecimal getSentiment() { return sentiment; }
}
