package io.github.hotspot2009.absa.api.web;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

@RestControllerAdvice
public class ApiErrors {

    @ExceptionHandler(ApiException.class)
    ResponseEntity<Dtos.Error> api(ApiException e) {
        return ResponseEntity.status(e.status()).body(new Dtos.Error(e.code(), e.getMessage()));
    }

    @ExceptionHandler(MissingServletRequestParameterException.class)
    ResponseEntity<Dtos.Error> missing(MissingServletRequestParameterException e) {
        return api(ApiException.badRequest(e.getParameterName() + " is required."));
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ResponseEntity<Dtos.Error> mismatch(MethodArgumentTypeMismatchException e) {
        return api(ApiException.badRequest(e.getName() + " must be a whole number."));
    }
}
