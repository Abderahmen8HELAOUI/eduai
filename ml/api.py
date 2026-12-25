"""API d'inférence. Lancer :  uvicorn api:app --port 8000"""
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from core import EduAI

app = FastAPI(title="EduAI - service de prédiction", version="1.0.0")
engine = EduAI()


class Camel(BaseModel):
    """JSON en camelCase (Java, TypeScript), Python en snake_case."""
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, protected_namespaces=())


class Student(Camel):
    previous_exam_score: float = Field(ge=0, le=100)
    attendance_percentage: float = Field(ge=0, le=100)
    study_hours_per_day: float = Field(ge=0, le=12)
    practice_tests_completed: int = Field(ge=0, le=20)
    sleep_hours: float = Field(ge=3, le=12)
    stress_level: int = Field(ge=1, le=10)
    exam_anxiety_level: float = Field(ge=1, le=10)
    exam_preparation_days: int = Field(ge=0, le=30)
    time_management_score: float = Field(ge=0, le=100)
    exam_difficulty: Literal["Easy", "Medium", "Hard"]


class Profile(Camel):
    key: str
    name: str
    description: str


class Recommendation(Camel):
    lever: str
    label: str
    current: float
    target: float
    unit: str
    advice: str
    gain: float


class Analysis(Camel):
    predicted_score: float
    score_low: float
    score_high: float
    fail_probability: float
    at_risk: bool
    risk_level: Literal["FAIBLE", "MODERE", "ELEVE"]
    profile: Profile
    recommendations: list[Recommendation]
    potential_score: float
    model_version: str


@app.get("/health")
def health():
    return {"status": "UP", "modelVersion": engine.meta["version"]}


@app.post("/predict", response_model=Analysis)
def predict(student: Student):
    return engine.analyse(student.model_dump())
