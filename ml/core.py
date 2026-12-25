"""Cœur d'EduAI : variables, prédiction, profil et recommandations.

Utilisé par train.py (entraînement) et par api.py (inférence).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

ARTIFACTS = Path(__file__).parent / "artifacts"

# Variables connues AVANT l'examen et utiles au modèle.
# Valeur = contrainte de monotonie : +1 la note ne peut que monter avec la variable,
# -1 elle ne peut que descendre.
FEATURES = {
    "previous_exam_score": 1,
    "attendance_percentage": 1,
    "study_hours_per_day": 1,
    "practice_tests_completed": 1,
    "sleep_hours": 1,
    "stress_level": -1,
    "exam_anxiety_level": -1,
    "exam_preparation_days": 1,
    "time_management_score": 1,
    "exam_difficulty": -1,
}
COLUMNS = list(FEATURES)
DIFFICULTY = {"Easy": 0, "Medium": 1, "Hard": 2}

# Connues seulement PENDANT ou APRÈS l'examen : les utiliser serait une fuite de données.
LEAKAGE = ["questions_correct", "questions_attempted", "performance_grade",
           "pass_status", "performance_level"]

CLUSTER_COLUMNS = ["previous_exam_score", "study_hours_per_day", "practice_tests_completed",
                   "attendance_percentage", "sleep_hours", "stress_level"]

PROFILES = {
    "intensif": ("Travailleur intensif",
                 "Beaucoup d'heures d'étude et d'examens blancs. Garder ce rythme sans rogner sur le sommeil."),
    "serein": ("Serein et reposé",
               "Stress plus bas et sommeil plus long que les autres. La marge de progression est dans l'entraînement."),
    "acquis": ("Bons acquis, peu d'entraînement",
               "Bon niveau antérieur et bonne présence, mais peu d'étude et peu d'examens blancs."),
    "fragile": ("Fragile à accompagner",
                "Résultats antérieurs et présence plus bas. Priorité à l'assiduité et à un suivi rapproché."),
}

# levier : (libellé, pas maximal, cible, unité, conseil)
LEVERS = {
    "study_hours_per_day": ("Temps d'étude", 1.0, 5.0, "h/jour",
                            "Ajouter une séance courte et régulière plutôt qu'une longue séance ponctuelle."),
    "practice_tests_completed": ("Examens blancs", 3, 10, "tests",
                                 "Faire des examens blancs en temps limité, puis corriger chaque erreur."),
    "exam_preparation_days": ("Préparation anticipée", 7, 21, "jours",
                              "Commencer les révisions plus tôt et les répartir par chapitre."),
    "attendance_percentage": ("Assiduité", 5, 95, "%",
                              "Viser une présence plus régulière et rattraper vite les cours manqués."),
    "sleep_hours": ("Sommeil", 1.0, 8.0, "h/nuit",
                    "Fixer une heure de coucher stable, surtout la semaine de l'examen."),
    "time_management_score": ("Gestion du temps", 10, 90, "/100",
                              "Planifier la semaine et s'entraîner à répartir le temps entre les questions."),
    "stress_level": ("Gestion du stress", -2, 6, "/10",
                     "Prévoir des pauses, et en parler à un enseignant ou à un conseiller si le stress dure."),
}
MIN_GAIN = 0.5  # en points sur 100 : en dessous, on n'affiche pas la piste


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Garde les variables du modèle et encode la difficulté (ordre naturel)."""
    x = df[COLUMNS].copy()
    x["exam_difficulty"] = x["exam_difficulty"].map(DIFFICULTY)
    if x["exam_difficulty"].isna().any():
        raise ValueError("exam_difficulty doit valoir Easy, Medium ou Hard")
    return x.astype(float)


def cluster_matrix(x: pd.DataFrame) -> pd.DataFrame:
    z = x[CLUSTER_COLUMNS].copy()
    z["study_hours_per_day"] = np.log(z["study_hours_per_day"].clip(lower=0.1))  # distribution asymétrique
    return z


class EduAI:
    def __init__(self, path: Path = ARTIFACTS):
        self.regressor = xgb.Booster(model_file=path / "regressor.json")
        self.classifier = xgb.Booster(model_file=path / "classifier.json")
        self.meta = json.loads((path / "meta.json").read_text(encoding="utf-8"))

    def score(self, x: pd.DataFrame) -> np.ndarray:
        return np.clip(self.regressor.predict(xgb.DMatrix(x[COLUMNS])), 0, 100)

    def fail_probability(self, x: pd.DataFrame) -> np.ndarray:
        return self.classifier.predict(xgb.DMatrix(x[COLUMNS]))

    def profile(self, x: pd.DataFrame) -> list[str]:
        km = self.meta["kmeans"]
        z = (cluster_matrix(x).to_numpy() - np.array(km["mean"])) / np.array(km["std"])
        distances = ((z[:, None, :] - np.array(km["centroids"])[None]) ** 2).sum(axis=2)
        return [km["profiles"][i] for i in distances.argmin(axis=1)]

    def recommend(self, x: pd.DataFrame) -> dict:
        """Simule un petit progrès réaliste sur chaque levier et classe les gains prédits."""
        base = float(self.score(x)[0])
        rows, items = [], []
        combined = x.copy()
        for col, (label, step, target, unit, advice) in LEVERS.items():
            now = float(x[col].iloc[0])
            goal = min(now + step, target) if step > 0 else max(now + step, target)
            if (goal - now) * step <= 0:
                continue  # objectif déjà atteint
            changed = x.copy()
            changed[col] = goal
            rows.append(changed)
            items.append({"lever": col, "label": label, "current": round(now, 1),
                          "target": round(goal, 1), "unit": unit, "advice": advice})
        if rows:
            for item, value in zip(items, self.score(pd.concat(rows))):
                item["gain"] = round(float(value) - base, 1)
        items = sorted((i for i in items if i["gain"] >= MIN_GAIN), key=lambda i: -i["gain"])[:4]
        for item in items:
            combined[item["lever"]] = item["target"]
        return {"items": items, "potential_score": round(float(self.score(combined)[0]), 1)}

    def analyse(self, student: dict) -> dict:
        x = prepare(pd.DataFrame([student]))
        score = float(self.score(x)[0])
        probability = float(self.fail_probability(x)[0])
        threshold, margin = self.meta["threshold"], self.meta["interval_margin"]
        key = self.profile(x)[0]
        reco = self.recommend(x)
        return {
            "predicted_score": round(score, 1),
            "score_low": round(max(0.0, score - margin), 1),
            "score_high": round(min(100.0, score + margin), 1),
            "fail_probability": round(probability, 3),
            "at_risk": probability >= threshold,
            "risk_level": "ELEVE" if probability >= 0.5 else "MODERE" if probability >= threshold else "FAIBLE",
            "profile": {"key": key, "name": PROFILES[key][0], "description": PROFILES[key][1]},
            "recommendations": reco["items"],
            "potential_score": reco["potential_score"],
            "model_version": self.meta["version"],
        }
