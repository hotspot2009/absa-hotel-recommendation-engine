package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import org.hibernate.annotations.Immutable;

@Entity
@Immutable
@Table(name = "hotels")
public class Hotel {
    @Id
    private Long id;
    private String name;
    private String address;
    @ManyToOne(optional = false)
    @JoinColumn(name = "city_id")
    private City city;
    @Column(name = "avg_score", precision = 3, scale = 1)
    private BigDecimal avgScore;
    private Double lat;
    private Double lng;

    protected Hotel() {
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getAddress() { return address; }
    public City getCity() { return city; }
    public BigDecimal getAvgScore() { return avgScore; }
    public Double getLat() { return lat; }
    public Double getLng() { return lng; }
}
