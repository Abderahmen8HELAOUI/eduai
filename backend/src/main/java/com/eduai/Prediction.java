package com.eduai;

import com.eduai.Dtos.Analysis;
import com.eduai.Dtos.PredictionResponse;
import com.eduai.Dtos.Profile;
import jakarta.persistence.Column;
import jakarta.persistence.ElementCollection;
import jakarta.persistence.Embedded;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.OrderColumn;
import jakarta.persistence.Table;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "predictions")
public class Prediction {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 120)
    private String studentName;
    @Column(nullable = false)
    private Instant createdAt;
    @Embedded
    private StudentInput data;

    private double predictedScore;
    private double scoreLow;
    private double scoreHigh;
    private double failProbability;
    private boolean atRisk;
    private String riskLevel;
    private String profileKey;
    private String profileName;
    @Column(length = 500)
    private String profileDescription;
    private double potentialScore;
    private String modelVersion;
    @ElementCollection
    @OrderColumn(name = "item_order")
    private List<Recommendation> recommendations = new ArrayList<>();

    protected Prediction() {
        // requis par JPA
    }

    public Prediction(String studentName, StudentInput data, Analysis a) {
        this.studentName = studentName;
        this.data = data;
        this.createdAt = Instant.now();
        this.predictedScore = a.predictedScore();
        this.scoreLow = a.scoreLow();
        this.scoreHigh = a.scoreHigh();
        this.failProbability = a.failProbability();
        this.atRisk = a.atRisk();
        this.riskLevel = a.riskLevel();
        this.profileKey = a.profile().key();
        this.profileName = a.profile().name();
        this.profileDescription = a.profile().description();
        this.potentialScore = a.potentialScore();
        this.modelVersion = a.modelVersion();
        this.recommendations = new ArrayList<>(a.recommendations());
    }

    public PredictionResponse toResponse() {
        return new PredictionResponse(id, studentName, createdAt, data,
                new Analysis(predictedScore, scoreLow, scoreHigh, failProbability, atRisk, riskLevel,
                        new Profile(profileKey, profileName, profileDescription),
                        List.copyOf(recommendations), potentialScore, modelVersion));
    }
}
