package io.github.hotspot2009.absa.api.web;

import io.github.hotspot2009.absa.api.domain.Aspect;
import io.github.hotspot2009.absa.api.domain.AspectRepository;
import io.github.hotspot2009.absa.api.domain.CityRepository;
import io.github.hotspot2009.absa.api.domain.Hotel;
import io.github.hotspot2009.absa.api.domain.HotelRepository;
import io.github.hotspot2009.absa.api.web.Dtos.AspectCount;
import io.github.hotspot2009.absa.api.web.Dtos.AspectOfHotel;
import io.github.hotspot2009.absa.api.web.Dtos.AspectScore;
import io.github.hotspot2009.absa.api.web.Dtos.CityDto;
import io.github.hotspot2009.absa.api.web.Dtos.HotelDetail;
import io.github.hotspot2009.absa.api.web.Dtos.HotelWithCity;
import io.github.hotspot2009.absa.api.web.Dtos.RecommendationPage;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
@Transactional(readOnly = true)
public class ApiController {
    private final CityRepository cities;
    private final HotelRepository hotels;
    private final AspectRepository aspects;
    private final ReadQueries queries;

    public ApiController(CityRepository cities, HotelRepository hotels, AspectRepository aspects,
                         ReadQueries queries) {
        this.cities = cities;
        this.hotels = hotels;
        this.aspects = aspects;
        this.queries = queries;
    }

    @GetMapping("/cities")
    public List<CityDto> listCities() {
        return queries.cities();
    }

    @GetMapping("/aspects")
    public List<AspectCount> listAspects(@RequestParam(required = false) Long cityId) {
        if (cityId == null) {
            return queries.aspects();
        }
        requireCity(cityId);
        return queries.aspectsInCity(cityId);
    }

    @GetMapping("/recommendations")
    public RecommendationPage listRecommendations(@RequestParam long cityId, @RequestParam String aspect,
                                                  @RequestParam(defaultValue = "1") int page) {
        if (page < 1) {
            throw ApiException.badRequest("page must be 1 or more.");
        }
        Aspect found = requireAspect(aspect);
        requireCity(cityId);
        ReadQueries.RankingSummary summary = queries.ranking(cityId, found.getId());
        return new RecommendationPage(page, ReadQueries.PAGE_SIZE, summary.total(), summary.cityAverage(),
                summary.cityAverageScope(), queries.page(cityId, found.getId(), page));
    }

    @GetMapping("/hotels/{id}")
    public HotelDetail getHotelDetail(@PathVariable long id, @RequestParam String aspect) {
        Aspect found = requireAspect(aspect);
        Hotel hotel = hotels.findById(id).orElseThrow(() -> ApiException.unknownHotel(id));
        HotelWithCity summary = new HotelWithCity(hotel.getId(), hotel.getName(), hotel.getAddress(),
                hotel.getCity().getName(), hotel.getLat(), hotel.getLng());

        AspectOfHotel aspectOfHotel = queries.hotelAspect(id, found.getId())
                .map(s -> {
                    ReadQueries.RankingSummary pair = queries.ranking(hotel.getCity().getId(), found.getId());
                    return new AspectOfHotel(found.getName(), s.score(), s.average(), s.mentions(),
                            pair.cityAverage(), pair.cityAverageScope());
                })
                .orElse(null);

        List<AspectScore> strongest = queries.rankedAspects(id, false, 3);
        Set<String> inStrongest = strongest.stream().map(AspectScore::aspect).collect(Collectors.toSet());
        List<AspectScore> weakest = queries.rankedAspects(id, true, 6).stream()
                .filter(a -> !inStrongest.contains(a.aspect())).limit(3).toList();

        return new HotelDetail(summary, aspectOfHotel, strongest, weakest,
                aspectOfHotel == null ? List.of() : queries.bestReviews(id, found.getId()));
    }

    private void requireCity(long cityId) {
        if (!cities.existsById(cityId)) {
            throw ApiException.unknownCity(cityId);
        }
    }

    private Aspect requireAspect(String raw) {
        String name = raw.trim().toLowerCase(Locale.ROOT);
        if (name.isEmpty()) {
            throw ApiException.badRequest("aspect must not be empty.");
        }
        return aspects.findByName(name).orElseThrow(() -> ApiException.unknownAspect(raw.trim()));
    }
}
