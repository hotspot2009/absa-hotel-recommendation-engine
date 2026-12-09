package io.github.hotspot2009.absa.api;

import static org.assertj.core.api.Assertions.assertThat;

import com.atlassian.oai.validator.OpenApiInteractionValidator;
import com.atlassian.oai.validator.model.Request;
import com.atlassian.oai.validator.model.SimpleResponse;
import com.atlassian.oai.validator.report.LevelResolver;
import com.atlassian.oai.validator.report.ValidationReport;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Path;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

/**
 * Build-plan Z1 step 4: real responses from a running API, on real data, validated against openapi.yaml.
 * Not run by `mvn verify` (the name matches no Surefire pattern). Run it by name against a live stack:
 * LIVE_API_URL=http://api:8080 mvn test -Dtest=LiveContractCheck
 */
class LiveContractCheck {
    private static final String BASE = System.getenv().getOrDefault("LIVE_API_URL", "http://api:8080");
    private static final OpenApiInteractionValidator CONTRACT = OpenApiInteractionValidator
            .createForSpecificationUrl(Path.of("../docs/openapi.yaml").toAbsolutePath().toUri().toString())
            .withLevelResolver(LevelResolver.create()
                    .withLevel("validation.schema.additionalProperties", ValidationReport.Level.IGNORE).build())
            .build();
    private final HttpClient http = HttpClient.newHttpClient();

    private String get(String pathAndQuery, int expectedStatus) throws Exception {
        HttpResponse<String> res = http.send(HttpRequest.newBuilder(URI.create(BASE + pathAndQuery)).build(),
                HttpResponse.BodyHandlers.ofString());
        assertThat(res.statusCode()).as(pathAndQuery).isEqualTo(expectedStatus);
        String path = pathAndQuery.contains("?") ? pathAndQuery.substring(0, pathAndQuery.indexOf('?')) : pathAndQuery;
        ValidationReport report = CONTRACT.validateResponse(path, Request.Method.GET,
                SimpleResponse.Builder.status(res.statusCode())
                        .withContentType(res.headers().firstValue("Content-Type").orElse(""))
                        .withBody(res.body()).build());
        assertThat(report.getMessages()).as("%s against openapi.yaml", pathAndQuery).isEmpty();
        System.out.println("valid: " + pathAndQuery + " (" + res.body().length() + " bytes)");
        return res.body();
    }

    private static String first(String json, String regex) {
        Matcher m = Pattern.compile(regex).matcher(json);
        assertThat(m.find()).as("pattern %s", regex).isTrue();
        return m.group(1);
    }

    @Test
    void realResponsesMatchTheContract() throws Exception {
        String cities = get("/api/cities", 200);
        String london = first(cities, "\"id\":(\\d+),\"name\":\"London");
        get("/api/aspects", 200);
        get("/api/aspects?cityId=" + london, 200);
        String page1 = get("/api/recommendations?cityId=" + london + "&aspect=room", 200);
        get("/api/recommendations?cityId=" + london + "&aspect=room&page=2", 200);
        get("/api/recommendations?cityId=" + london + "&aspect=room&page=9999", 200);
        get("/api/recommendations?cityId=" + london + "&aspect=vibes", 404);
        String hotel = first(page1, "\"hotel\":\\{\"id\":(\\d+)");
        get("/api/hotels/" + hotel + "?aspect=room", 200);
        get("/api/hotels/" + hotel + "?aspect=wifi", 200);
        get("/api/hotels/999999?aspect=room", 404);
    }
}
