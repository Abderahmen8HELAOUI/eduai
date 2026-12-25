package com.eduai;

import java.time.Instant;

/** Ligne de l'historique. */
public record PredictionSummary(Long id, String studentName, Instant createdAt, double predictedScore,
                                double failProbability, String riskLevel, String profileName) {
}
