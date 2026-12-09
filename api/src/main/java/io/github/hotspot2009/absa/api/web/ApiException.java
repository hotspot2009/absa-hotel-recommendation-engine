package io.github.hotspot2009.absa.api.web;

import org.springframework.http.HttpStatus;

public class ApiException extends RuntimeException {
    private final HttpStatus status;
    private final String code;

    private ApiException(HttpStatus status, String code, String message) {
        super(message);
        this.status = status;
        this.code = code;
    }

    public static ApiException badRequest(String message) {
        return new ApiException(HttpStatus.BAD_REQUEST, "bad_request", message);
    }

    public static ApiException unknownCity(long id) {
        return new ApiException(HttpStatus.NOT_FOUND, "unknown_city", "No city with id " + id + ".");
    }

    public static ApiException unknownHotel(long id) {
        return new ApiException(HttpStatus.NOT_FOUND, "unknown_hotel", "No hotel with id " + id + ".");
    }

    public static ApiException unknownAspect(String aspect) {
        return new ApiException(HttpStatus.NOT_FOUND, "unknown_aspect",
                "No review mentions the aspect \"" + aspect + "\".");
    }

    public HttpStatus status() { return status; }

    public String code() { return code; }
}
