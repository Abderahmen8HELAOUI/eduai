package com.eduai;

import com.eduai.Dtos.Analysis;
import com.eduai.Dtos.PredictionRequest;
import com.eduai.Dtos.PredictionResponse;
import com.eduai.Dtos.Profile;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class PredictionServiceTest {
    private final MlClient ml = mock(MlClient.class);
    private final PredictionRepository repository = mock(PredictionRepository.class);
    private final PredictionService service = new PredictionService(ml, repository);

    @Test
    void createStoresTheAnalysis() {
        StudentInput input = new StudentInput(58.0, 78.0, 1.5, 3, 6.0, 9, 8.5, 7, 65.0, "Hard");
        Analysis analysis = new Analysis(36.2, 24.4, 48.0, 0.9, true, "ELEVE", new Profile("fragile", "Fragile", "..."),
                List.of(new Recommendation("sleep_hours", "Sommeil", 6, 7, "h/nuit", "...", 1.2)), 45, "1.0.0");
        when(ml.predict(input)).thenReturn(analysis);
        when(repository.save(any(Prediction.class))).thenAnswer(call -> call.getArgument(0));

        PredictionResponse response = service.create(new PredictionRequest("  Amine  ", input));

        assertEquals("Amine", response.studentName());
        assertEquals(analysis, response.analysis());
        assertEquals(input, response.data());
    }

    @Test
    void unknownIdIsReported() {
        when(repository.findById(7L)).thenReturn(Optional.empty());
        assertThrows(NoSuchElementException.class, () -> service.get(7));
    }
}
