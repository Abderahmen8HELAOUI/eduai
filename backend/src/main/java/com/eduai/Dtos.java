package com.eduai;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.time.Instant;
import java.util.List;

/** Objets échangés avec Angular et avec le service Python. */
public final class Dtos {
    private Dtos() {
    }

    public record PredictionRequest(@NotBlank @Size(max = 120) String studentName, @NotNull @Valid StudentInput data) {
    }

    public record Profile(String key, String name, String description) {
    }

    /** Réponse du service Python. */
    public record Analysis(double predictedScore, double scoreLow, double scoreHigh, double failProbability,
                           boolean atRisk, String riskLevel, Profile profile,
                           List<Recommendation> recommendations, double potentialScore, String modelVersion) {
    }

    public record PredictionResponse(Long id, String studentName, Instant createdAt, StudentInput data, Analysis analysis) {
    }

    public record PageResponse(List<PredictionSummary> items, long total, int page, int size) {
    }

    public record Stats(long total, long atRisk, double averageScore, List<GroupCount> byRisk, List<GroupCount> byProfile) {
    }
}
