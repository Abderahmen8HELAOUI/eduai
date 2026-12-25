import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

import pytest
from fastapi.testclient import TestClient

from api import app
from core import COLUMNS, LEAKAGE

client = TestClient(app)
STUDENT = {"previousExamScore": 58, "attendancePercentage": 78, "studyHoursPerDay": 1.5, "practiceTestsCompleted": 3,
           "sleepHours": 6, "stressLevel": 9, "examAnxietyLevel": 8.5, "examPreparationDays": 7,
           "timeManagementScore": 65, "examDifficulty": "Hard"}


def predict(**changes):
    r = client.post("/predict", json=STUDENT | changes)
    assert r.status_code == 200, r.text
    return r.json()


def test_no_leakage():
    assert not set(COLUMNS) & set(LEAKAGE)


def test_weak_student_is_flagged():
    a = predict()
    assert a["atRisk"] and a["riskLevel"] == "ELEVE"
    assert a["scoreLow"] <= a["predictedScore"] <= a["scoreHigh"]
    assert a["recommendations"] and a["potentialScore"] > a["predictedScore"]


def test_strong_student_is_not_flagged():
    a = predict(previousExamScore=90, attendancePercentage=95, studyHoursPerDay=5, practiceTestsCompleted=10, sleepHours=8,
                stressLevel=6, examAnxietyLevel=5, examPreparationDays=25, timeManagementScore=90, examDifficulty="Easy")
    assert not a["atRisk"] and a["predictedScore"] > 80


@pytest.mark.parametrize("field,low,high", [("studyHoursPerDay", 1, 4), ("practiceTestsCompleted", 2, 9),
                                            ("attendancePercentage", 60, 95), ("sleepHours", 5, 8)])
def test_better_habits_never_hurt(field, low, high):
    a, b = predict(**{field: low}), predict(**{field: high})
    assert b["predictedScore"] >= a["predictedScore"] and b["failProbability"] <= a["failProbability"]


def test_recommendations_sorted_and_useful():
    gains = [r["gain"] for r in predict()["recommendations"]]
    assert gains == sorted(gains, reverse=True) and min(gains) >= 0.5


@pytest.mark.parametrize("change", [{"attendancePercentage": 140}, {"examDifficulty": "Impossible"}, {"sleepHours": None}])
def test_invalid_input(change):
    assert client.post("/predict", json=STUDENT | change).status_code == 422
