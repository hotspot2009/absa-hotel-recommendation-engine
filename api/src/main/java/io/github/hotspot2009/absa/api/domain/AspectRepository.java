package io.github.hotspot2009.absa.api.domain;

import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AspectRepository extends JpaRepository<Aspect, Long> {
    Optional<Aspect> findByName(String name);
}
