package io.github.hotspot2009.absa.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.contains;
import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.nullValue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.atlassian.oai.validator.OpenApiInteractionValidator;
import com.atlassian.oai.validator.model.Request;
import com.atlassian.oai.validator.model.SimpleResponse;
import com.atlassian.oai.validator.report.LevelResolver;
import com.atlassian.oai.validator.report.ValidationReport;
import org.hamcrest.Description;
import org.hamcrest.Matcher;
import org.hamcrest.TypeSafeMatcher;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.test.web.servlet.MvcResult;

/** B2 and B3: every endpoint against a real migrated Postgres, every response checked against openapi.yaml. */
@SpringBootTest
@AutoConfigureMockMvc
class ApiIntegrationTest {
    // The validator adds additionalProperties: false to each allOf part, which rejects HotelDetail.hotel
    // (HotelSummary allOf {city}). openapi.yaml never forbids extra properties, so that one check is off;
    // the tests below assert the fields themselves.
    private static final OpenApiInteractionValidator CONTRACT =
            OpenApiInteractionValidator.createForSpecificationUrl(
                            java.nio.file.Path.of("../docs/openapi.yaml").toAbsolutePath().toUri().toString())
                    .withLevelResolver(LevelResolver.create()
                            .withLevel("validation.schema.additionalProperties", ValidationReport.Level.IGNORE)
                            .build())
                    .build();

    @Autowired
    MockMvc mvc;

    @BeforeAll
    static void database() throws Exception {
        TestDatabase.reset();
    }

    @DynamicPropertySource
    static void datasource(DynamicPropertyRegistry r) {
        r.add("spring.datasource.url", () -> TestDatabase.URL);
        r.add("spring.datasource.username", () -> TestDatabase.USER);
        r.add("spring.datasource.password", () -> TestDatabase.PASSWORD);
    }

    /** GET a URL, assert the status, and check the response against the contract. */
    private ResultActions call(String url, int expectedStatus) throws Exception {
        ResultActions actions = mvc.perform(get(url)).andExpect(status().is(expectedStatus));
        MvcResult result = actions.andReturn();
        String path = url.contains("?") ? url.substring(0, url.indexOf('?')) : url;
        ValidationReport report = CONTRACT.validateResponse(path, Request.Method.GET,
                SimpleResponse.Builder.status(result.getResponse().getStatus())
                        .withContentType(result.getResponse().getContentType())
                        .withBody(result.getResponse().getContentAsString()).build());
        assertThat(report.getMessages()).as("response of %s against openapi.yaml", url).isEmpty();
        return actions;
    }

    /** JsonPath reads long decimals as BigDecimal and short ones as Double; compare either. */
    /** The room C every London hotel is pulled toward in the fixture: 4.849 / 18. */
    private static final double ROOM_C = 4.849 / 18;

    private static Matcher<Number> near(double expected, double tolerance) {
        return new TypeSafeMatcher<>() {
            @Override
            protected boolean matchesSafely(Number actual) {
                return Math.abs(actual.doubleValue() - expected) <= tolerance;
            }

            @Override
            public void describeTo(Description d) {
                d.appendText("a number within " + tolerance + " of " + expected);
            }
        };
    }

    @Test
    void citiesOrderedByNameWithHotelCounts() throws Exception {
        call("/api/cities", 200)
                .andExpect(jsonPath("$[*].name", contains("London, United Kingdom", "Paris, France")))
                .andExpect(jsonPath("$[0].hotelCount").value(12))
                .andExpect(jsonPath("$[1].hotelCount").value(3));
    }

    @Test
    void aspectsMostMentionedFirst() throws Exception {
        call("/api/aspects", 200)
                .andExpect(jsonPath("$[0].aspect").value("room"))
                .andExpect(jsonPath("$[0].mentions").value(18))
                .andExpect(jsonPath("$", hasSize(6)));
    }

    @Test
    void aspectsInOneCityUseThatCitysCounts() throws Exception {
        call("/api/aspects?cityId=2", 200)
                .andExpect(jsonPath("$[*].aspect", contains("room", "wifi")))
                .andExpect(jsonPath("$[0].mentions").value(3));
    }

    @Test
    void aspectsForUnknownCity() throws Exception {
        call("/api/aspects?cityId=99", 404).andExpect(jsonPath("$.code").value("unknown_city"));
    }

    @Test
    void firstPageHoldsRanksOneToTen() throws Exception {
        call("/api/recommendations?cityId=1&aspect=room", 200)
                .andExpect(jsonPath("$.page").value(1))
                .andExpect(jsonPath("$.pageSize").value(10))
                .andExpect(jsonPath("$.total").value(12))
                .andExpect(jsonPath("$.rows", hasSize(10)))
                // C for room: London has 15 mentions, under 30, so it borrows room across all cities:
                // London 1.3845 (hotel 1) + 2.2 (hotels 2 to 12) + Paris 3 * 0.4215 = 4.849, over 18 mentions.
                // With m = 2, a one-mention hotel scores (x + 2C) / 3, and hotel 1 (4 mentions) (1.3845 + 2C) / 6.
                .andExpect(jsonPath("$.rows[0].hotel.name").value("London Hotel 02"))
                .andExpect(jsonPath("$.rows[0].score", near((0.7 + 2 * ROOM_C) / 3, 1e-9)))
                .andExpect(jsonPath("$.rows[3].hotel.name").value("London Hotel 01"))
                .andExpect(jsonPath("$.rows[3].mentions").value(4))
                .andExpect(jsonPath("$.rows[3].score", near((1.3845 + 2 * ROOM_C) / 6, 1e-9)))
                .andExpect(jsonPath("$.rows[4].hotel.name").value("London Hotel 05"))
                .andExpect(jsonPath("$.cityAverage", near(ROOM_C, 1e-9)))
                .andExpect(jsonPath("$.cityAverageScope").value("allCities"));
    }

    @Test
    void secondPageHoldsTheRest() throws Exception {
        call("/api/recommendations?cityId=1&aspect=room&page=2", 200)
                .andExpect(jsonPath("$.rows[*].rank", contains(11, 12)))
                .andExpect(jsonPath("$.rows[1].hotel.name").value("London Hotel 12"));
    }

    @Test
    void pagePastTheLastIsEmptyWithTheRightTotal() throws Exception {
        call("/api/recommendations?cityId=1&aspect=room&page=3", 200)
                .andExpect(jsonPath("$.rows", hasSize(0)))
                .andExpect(jsonPath("$.total").value(12));
    }

    @Test
    void knownAspectNobodyInTheCityMentions() throws Exception {
        call("/api/recommendations?cityId=1&aspect=wifi", 200)
                .andExpect(jsonPath("$.total").value(0))
                .andExpect(jsonPath("$.cityAverage", nullValue()))
                .andExpect(jsonPath("$.cityAverageScope", nullValue()))
                .andExpect(jsonPath("$.rows", hasSize(0)));
    }

    @Test
    void hotelWithoutCoordinatesHasNullLatLng() throws Exception {
        call("/api/recommendations?cityId=1&aspect=room", 200)
                .andExpect(jsonPath("$.rows[2].hotel.id").value(4))
                .andExpect(jsonPath("$.rows[2].hotel.lat", nullValue()))
                .andExpect(jsonPath("$.rows[2].hotel.lng", nullValue()));
        call("/api/hotels/4?aspect=room", 200).andExpect(jsonPath("$.hotel.lat", nullValue()));
    }

    @Test
    void aspectNameIsMatchedCaseInsensitively() throws Exception {
        call("/api/recommendations?cityId=1&aspect=ROOM", 200).andExpect(jsonPath("$.total").value(12));
    }

    @Test
    void recommendationErrors() throws Exception {
        call("/api/recommendations?cityId=1&aspect=room&page=0", 400).andExpect(jsonPath("$.code").value("bad_request"));
        call("/api/recommendations?aspect=room", 400).andExpect(jsonPath("$.code").value("bad_request"));
        call("/api/recommendations?cityId=abc&aspect=room", 400).andExpect(jsonPath("$.code").value("bad_request"));
        call("/api/recommendations?cityId=1&aspect=", 400).andExpect(jsonPath("$.code").value("bad_request"));
        call("/api/recommendations?cityId=99&aspect=room", 404).andExpect(jsonPath("$.code").value("unknown_city"));
        call("/api/recommendations?cityId=1&aspect=vibes", 404)
                .andExpect(jsonPath("$.code").value("unknown_aspect"))
                .andExpect(jsonPath("$.message").value("No review mentions the aspect \"vibes\"."));
    }

    @Test
    void hotelDetailForTheSearchedAspect() throws Exception {
        call("/api/hotels/1?aspect=room", 200)
                .andExpect(jsonPath("$.hotel.id").value(1))
                .andExpect(jsonPath("$.hotel.name").value("London Hotel 01"))
                .andExpect(jsonPath("$.hotel.address").value("1 Test Street London United Kingdom"))
                .andExpect(jsonPath("$.hotel.city").value("London, United Kingdom"))
                .andExpect(jsonPath("$.aspect.name").value("room"))
                .andExpect(jsonPath("$.aspect.mentions").value(4))
                // the list's score, and the plain average (0.8 + 0.6249 + 0.4 - 0.4404) / 4 before the pull
                .andExpect(jsonPath("$.aspect.score", near((1.3845 + 2 * ROOM_C) / 6, 1e-9)))
                .andExpect(jsonPath("$.aspect.average", near(0.346125, 1e-9)))
                .andExpect(jsonPath("$.aspect.cityAverage", near(ROOM_C, 1e-9)))
                .andExpect(jsonPath("$.aspect.cityAverageScope").value("allCities"))
                // Only hotel 1 mentions staff, location and breakfast, so each one's C is its own average and
                // its score equals it: staff 0.5176, location 0.51315, room 0.3205, breakfast -0.42115.
                .andExpect(jsonPath("$.strongest[*].aspect", contains("staff", "location", "room")))
                .andExpect(jsonPath("$.strongest[0].score", near(0.5176, 1e-9)))
                .andExpect(jsonPath("$.weakest[*].aspect", contains("breakfast")))
                .andExpect(jsonPath("$.reviews[*].id", contains(1, 101, 102)))
                .andExpect(jsonPath("$.reviews[1].text").value("Great room and friendly staff."))
                .andExpect(jsonPath("$.reviews[1].score", near(0.6249, 1e-9)));
    }

    @Test
    void hotelWithNoMentionOfTheAspect() throws Exception {
        call("/api/hotels/13?aspect=staff", 200)
                .andExpect(jsonPath("$.aspect", nullValue()))
                .andExpect(jsonPath("$.reviews", hasSize(0)))
                .andExpect(jsonPath("$.strongest", hasSize(0)));
    }

    @Test
    void hotelErrors() throws Exception {
        call("/api/hotels/99999?aspect=room", 404)
                .andExpect(jsonPath("$.code").value("unknown_hotel"))
                .andExpect(jsonPath("$.message").value("No hotel with id 99999."));
        call("/api/hotels/1?aspect=vibes", 404).andExpect(jsonPath("$.code").value("unknown_aspect"));
        call("/api/hotels/1", 400).andExpect(jsonPath("$.code").value("bad_request"));
    }
}
