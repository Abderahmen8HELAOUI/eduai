package com.eduai;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

@Embeddable
public record Recommendation(
        String lever,
        String label,
        @Column(name = "current_level") double current,
        @Column(name = "target_level") double target,
        String unit,
        @Column(length = 500) String advice,
        double gain) {
}
