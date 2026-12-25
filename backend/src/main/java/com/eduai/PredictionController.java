package com.eduai;

import com.eduai.Dtos.PageResponse;
import com.eduai.Dtos.PredictionRequest;
import com.eduai.Dtos.PredictionResponse;
import com.eduai.Dtos.Stats;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class PredictionController {
    private final PredictionService service;

    public PredictionController(PredictionService service) {
        this.service = service;
    }

    @PostMapping("/predictions")
    @ResponseStatus(HttpStatus.CREATED)
    public PredictionResponse create(@Valid @RequestBody PredictionRequest request) {
        return service.create(request);
    }

    @GetMapping("/predictions")
    public PageResponse list(@RequestParam(name = "page", defaultValue = "0") int page,
                             @RequestParam(name = "size", defaultValue = "20") int size) {
        return service.list(page, size);
    }

    @GetMapping("/predictions/{id}")
    public PredictionResponse get(@PathVariable("id") long id) {
        return service.get(id);
    }

    @DeleteMapping("/predictions/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable("id") long id) {
        service.delete(id);
    }

    @GetMapping("/stats")
    public Stats stats() {
        return service.stats();
    }
}
