package io.github.hotspot2009.absa.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.Immutable;

@Entity
@Immutable
@Table(name = "aspects")
public class Aspect {
    @Id
    private Long id;
    private String name;
    @Column(name = "mention_count")
    private Integer mentionCount;

    protected Aspect() {
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public Integer getMentionCount() { return mentionCount; }
}
