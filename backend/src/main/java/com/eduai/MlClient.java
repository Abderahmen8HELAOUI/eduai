package com.eduai;

import com.eduai.Dtos.Analysis;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.time.Duration;

/** Seul point de contact avec le service Python. */
@Component
public class MlClient {
    private final RestClient http;

    public MlClient(@Value("${eduai.ml-url}") String baseUrl) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(2));
        factory.setReadTimeout(Duration.ofSeconds(10));
        this.http = RestClient.builder().baseUrl(baseUrl).requestFactory(factory).build();
    }

    public Analysis predict(StudentInput input) {
        return http.post().uri("/predict").contentType(MediaType.APPLICATION_JSON)
                .body(input).retrieve().body(Analysis.class);
    }
}
