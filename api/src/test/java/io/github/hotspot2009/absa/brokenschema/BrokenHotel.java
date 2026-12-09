package io.github.hotspot2009.absa.brokenschema;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

/** The hotels table as an entity that expects a column the schema doesn't have. */
@Entity
@Table(name = "hotels")
public class BrokenHotel {
    @Id
    private Long id;
    private Integer stars;
}
