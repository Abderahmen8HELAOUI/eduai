package com.eduai;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;

public interface PredictionRepository extends JpaRepository<Prediction, Long> {
    @Query(value = """
            select new com.eduai.PredictionSummary(p.id, p.studentName, p.createdAt, p.predictedScore,
                   p.failProbability, p.riskLevel, p.profileName)
            from Prediction p order by p.createdAt desc""",
            countQuery = "select count(p) from Prediction p")
    Page<PredictionSummary> findSummaries(Pageable pageable);

    long countByAtRiskTrue();

    @Query("select avg(p.predictedScore) from Prediction p")
    Double averageScore();

    @Query("select new com.eduai.GroupCount(p.riskLevel, count(p)) from Prediction p group by p.riskLevel")
    List<GroupCount> countByRisk();

    @Query("select new com.eduai.GroupCount(p.profileName, count(p)) from Prediction p group by p.profileName")
    List<GroupCount> countByProfile();
}
