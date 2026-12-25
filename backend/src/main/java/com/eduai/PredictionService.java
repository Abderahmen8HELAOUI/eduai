package com.eduai;

import com.eduai.Dtos.Analysis;
import com.eduai.Dtos.PageResponse;
import com.eduai.Dtos.PredictionRequest;
import com.eduai.Dtos.PredictionResponse;
import com.eduai.Dtos.Stats;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.NoSuchElementException;

@Service
public class PredictionService {
    private final MlClient ml;
    private final PredictionRepository repository;

    public PredictionService(MlClient ml, PredictionRepository repository) {
        this.ml = ml;
        this.repository = repository;
    }

    /** Sans @Transactional : l'appel réseau ne doit pas bloquer une connexion à la base. */
    public PredictionResponse create(PredictionRequest request) {
        Analysis analysis = ml.predict(request.data());
        return repository.save(new Prediction(request.studentName().strip(), request.data(), analysis)).toResponse();
    }

    @Transactional(readOnly = true)
    public PredictionResponse get(long id) {
        return find(id).toResponse();
    }

    @Transactional(readOnly = true)
    public PageResponse list(int page, int size) {
        Page<PredictionSummary> p = repository.findSummaries(
                PageRequest.of(Math.max(page, 0), Math.min(Math.max(size, 1), 100)));
        return new PageResponse(p.getContent(), p.getTotalElements(), p.getNumber(), p.getSize());
    }

    @Transactional
    public void delete(long id) {
        repository.delete(find(id));
    }

    @Transactional(readOnly = true)
    public Stats stats() {
        Double average = repository.averageScore();
        return new Stats(repository.count(), repository.countByAtRiskTrue(), average == null ? 0 : average,
                repository.countByRisk(), repository.countByProfile());
    }

    private Prediction find(long id) {
        return repository.findById(id).orElseThrow(() -> new NoSuchElementException("Analyse " + id + " introuvable"));
    }
}
