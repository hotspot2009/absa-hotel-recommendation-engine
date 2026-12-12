package io.github.hotspot2009.absa.api.web;

import java.util.List;

/** Response bodies, shaped by docs/openapi.yaml, which wins over every other doc. */
public final class Dtos {
    private Dtos() {
    }

    public record CityDto(long id, String name, Double lat, Double lng, int hotelCount) {
    }

    public record AspectCount(String aspect, long mentions) {
    }

    public record HotelSummary(long id, String name, String address, Double lat, Double lng) {
    }

    public record RecommendationRow(int rank, double score, int mentions, HotelSummary hotel) {
    }

    public record RecommendationPage(int page, int pageSize, long total, Double cityAverage,
                                     String cityAverageScope, List<RecommendationRow> rows) {
    }

    public record HotelWithCity(long id, String name, String address, String city, Double lat, Double lng) {
    }

    public record AspectOfHotel(String name, double score, double average, int mentions, double cityAverage,
                                String cityAverageScope) {
    }

    public record AspectScore(String aspect, double score, int mentions) {
    }

    public record BestReview(long id, String text, double score) {
    }

    public record HotelDetail(HotelWithCity hotel, AspectOfHotel aspect, List<AspectScore> strongest,
                              List<AspectScore> weakest, List<BestReview> reviews) {
    }

    public record Error(String code, String message) {
    }
}
