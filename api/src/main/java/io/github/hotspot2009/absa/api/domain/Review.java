package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import java.time.LocalDate;
import org.hibernate.annotations.Immutable;

@Entity
@Immutable
@Table(name = "reviews")
public class Review {
    @Id
    private Long id;
    @ManyToOne(optional = false)
    @JoinColumn(name = "hotel_id")
    private Hotel hotel;
    private String text;
    @Column(name = "clean_text")
    private String cleanText;
    @Column(name = "polarity_label")
    private String polarityLabel;
    @Column(name = "review_date")
    private LocalDate reviewDate;
    @Column(name = "reviewer_score", precision = 3, scale = 1)
    private BigDecimal reviewerScore;
    private Short stage;

    protected Review() {
    }

    public Long getId() { return id; }
    public Hotel getHotel() { return hotel; }
    public String getText() { return text; }
    public String getCleanText() { return cleanText; }
    public String getPolarityLabel() { return polarityLabel; }
    public LocalDate getReviewDate() { return reviewDate; }
    public BigDecimal getReviewerScore() { return reviewerScore; }
    public Short getStage() { return stage; }
}
