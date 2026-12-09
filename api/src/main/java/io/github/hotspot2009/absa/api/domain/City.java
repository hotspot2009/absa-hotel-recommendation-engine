package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.Immutable;

/** Only the pipeline writes; the API maps tables read-only so ddl-auto=validate can check them. */
@Entity
@Immutable
@Table(name = "cities")
public class City {
    @Id
    private Long id;
    private String name;
    private Double lat;
    private Double lng;

    protected City() {
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public Double getLat() { return lat; }
    public Double getLng() { return lng; }
}
