package io.github.hotspot2009.absa.api;

import static org.assertj.core.api.Assertions.assertThatThrownBy;

import io.github.hotspot2009.absa.brokenschema.BrokenApp;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;

/** B1: an entity that no longer matches its table stops the app at startup (ddl-auto=validate). */
class SchemaValidationTest {

    @BeforeAll
    static void database() throws Exception {
        TestDatabase.reset();
    }

    @Test
    void mismatchedEntityFailsStartup() {
        assertThatThrownBy(() -> new SpringApplicationBuilder(BrokenApp.class)
                .web(WebApplicationType.NONE)
                // Arguments, so they win over the app's own application.properties.
                .run("--spring.datasource.url=" + TestDatabase.URL,
                        "--spring.datasource.username=" + TestDatabase.USER,
                        "--spring.datasource.password=" + TestDatabase.PASSWORD,
                        "--spring.jpa.hibernate.ddl-auto=validate", "--spring.flyway.enabled=false").close())
                .rootCause().hasMessageContaining("missing column [stars]");
    }
}
