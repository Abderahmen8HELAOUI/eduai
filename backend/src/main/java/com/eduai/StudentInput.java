package com.eduai;

import jakarta.persistence.Embeddable;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

/** Les 10 variables du modèle. Mêmes noms et mêmes bornes que dans api.py. */
@Embeddable
public record StudentInput(
        @NotNull @DecimalMin("0") @DecimalMax("100") Double previousExamScore,
        @NotNull @DecimalMin("0") @DecimalMax("100") Double attendancePercentage,
        @NotNull @DecimalMin("0") @DecimalMax("12") Double studyHoursPerDay,
        @NotNull @Min(0) @Max(20) Integer practiceTestsCompleted,
        @NotNull @DecimalMin("3") @DecimalMax("12") Double sleepHours,
        @NotNull @Min(1) @Max(10) Integer stressLevel,
        @NotNull @DecimalMin("1") @DecimalMax("10") Double examAnxietyLevel,
        @NotNull @Min(0) @Max(30) Integer examPreparationDays,
        @NotNull @DecimalMin("0") @DecimalMax("100") Double timeManagementScore,
        @NotNull @Pattern(regexp = "Easy|Medium|Hard") String examDifficulty) {
}
