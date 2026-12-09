package io.github.hotspot2009.absa.api;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.Statement;
import org.flywaydb.core.Flyway;

/**
 * Wipes the test database, migrates it from ../db/migrations (the files the migrate service runs),
 * and loads the fixture. Runs before any Spring context, so ddl-auto=validate sees the real schema.
 */
public final class TestDatabase {
    public static final String URL = System.getenv().getOrDefault("TEST_DATABASE_URL",
            "jdbc:postgresql://db:5432/absa_api_test");
    public static final String USER = System.getenv().getOrDefault("TEST_DATABASE_USER", "absa");
    public static final String PASSWORD = System.getenv().getOrDefault("TEST_DATABASE_PASSWORD", "absa");
    private static boolean ready;

    private TestDatabase() {
    }

    public static synchronized void reset() throws Exception {
        if (ready) {
            return;
        }
        Flyway flyway = Flyway.configure().dataSource(URL, USER, PASSWORD)
                .locations("filesystem:../db/migrations").cleanDisabled(false).load();
        flyway.clean();
        flyway.migrate();
        String fixture = Files.readString(Path.of("src/test/resources/fixture.sql"), StandardCharsets.UTF_8);
        try (Connection c = DriverManager.getConnection(URL, USER, PASSWORD); Statement s = c.createStatement()) {
            s.execute(fixture);
        }
        ready = true;
    }
}
