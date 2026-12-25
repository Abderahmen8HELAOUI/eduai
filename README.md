# EduAI

Prédiction de la note d'examen, détection du risque d'échec, profils d'apprentissage et recommandations.

```
Angular (4200)  ->  Spring Boot (8080)  ->  service Python FastAPI (8000)
                          |
                    H2 ou PostgreSQL
```

| Dossier    | Rôle |
|------------|------|
| `ml/`      | `train.py` entraîne, `core.py` prédit et recommande, `api.py` expose `/predict` |
| `backend/` | API REST, validation, historique en base (Spring Boot 4.1, Java 21) |
| `frontend/`| Formulaire, historique, suivi (Angular 22) |

Les modèles entraînés sont fournis dans `ml/artifacts/` : l'application démarre sans réentraînement.

## Lancer en développement

Prérequis : Python 3.11+, Java 21, Maven, Node 24 (ou 22.22.3+). Un terminal par service.

```bash
# 1. Service Python
cd ml
python -m venv .venv && source .venv/bin/activate    # Windows : .venv\Scripts\activate
pip install -r requirements.txt
uvicorn api:app --port 8000            # documentation : http://localhost:8000/docs

# 2. Backend
cd backend
mvn spring-boot:run

# 3. Frontend
cd frontend
npm install
npm start                              # http://localhost:4200
```

## Lancer avec Docker

```bash
cp .env.example .env                   # puis choisir un mot de passe
docker compose up --build              # http://localhost:4200
```

## Tester et réentraîner

```bash
cd ml && pytest                        # 11 tests
cd backend && mvn test
cd ml && python train.py data/students.csv   # copier d'abord le CSV dans ml/data/ ; 2 à 3 min sur 2 cœurs
```

`train.py` réécrit `artifacts/` (modèles, `metrics.json`) et `figures/`. Redémarrer ensuite le service Python.

## API Spring Boot

| Méthode | Chemin | Rôle |
|---|---|---|
| POST | `/api/predictions` | Analyse un étudiant et enregistre le résultat |
| GET | `/api/predictions?page=0&size=20` | Historique |
| GET / DELETE | `/api/predictions/{id}` | Lire / supprimer une analyse |
| GET | `/api/stats` | Chiffres du suivi |

```bash
curl -X POST http://localhost:8080/api/predictions -H "Content-Type: application/json" -d '{
  "studentName": "Étudiant 001",
  "data": {"previousExamScore": 58, "attendancePercentage": 78, "studyHoursPerDay": 1.5,
           "practiceTestsCompleted": 3, "sleepHours": 6, "stressLevel": 9, "examAnxietyLevel": 8.5,
           "examPreparationDays": 7, "timeManagementScore": 65, "examDifficulty": "Hard"}}'
```

## Avant une mise en production

Il n'y a pas encore d'authentification : l'application n'écoute que sur `localhost`. Avant d'y mettre de vraies
données d'étudiants, ajouter Spring Security (comptes et rôles), HTTPS, une durée de conservation et des migrations Flyway.
