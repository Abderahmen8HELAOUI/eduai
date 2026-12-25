import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

export interface StudentInput {
  previousExamScore: number;
  attendancePercentage: number;
  studyHoursPerDay: number;
  practiceTestsCompleted: number;
  sleepHours: number;
  stressLevel: number;
  examAnxietyLevel: number;
  examPreparationDays: number;
  timeManagementScore: number;
  examDifficulty: string;
}
export type RiskLevel = 'FAIBLE' | 'MODERE' | 'ELEVE';
export interface Recommendation {
  lever: string; label: string; current: number; target: number; unit: string; advice: string; gain: number;
}
export interface Analysis {
  predictedScore: number; scoreLow: number; scoreHigh: number; failProbability: number; atRisk: boolean;
  riskLevel: RiskLevel; profile: { key: string; name: string; description: string };
  recommendations: Recommendation[]; potentialScore: number; modelVersion: string;
}
export interface Prediction {
  id: number; studentName: string; createdAt: string; data: StudentInput; analysis: Analysis;
}
export interface PredictionSummary {
  id: number; studentName: string; createdAt: string; predictedScore: number; failProbability: number;
  riskLevel: RiskLevel; profileName: string;
}
export interface Page { items: PredictionSummary[]; total: number; page: number; size: number; }
export interface GroupCount { name: string; count: number; }
export interface Stats {
  total: number; atRisk: number; averageScore: number; byRisk: GroupCount[]; byProfile: GroupCount[];
}

export const RISK_LABEL: Record<string, string> = { FAIBLE: 'Risque faible', MODERE: 'Risque modéré', ELEVE: 'Risque élevé' };

export function errorMessage(e: HttpErrorResponse): string {
  return e.error?.detail ?? 'Le serveur ne répond pas. Vérifiez que le backend est démarré, puis réessayez.';
}

@Injectable({ providedIn: 'root' })
export class Api {
  private readonly http = inject(HttpClient);
  create(studentName: string, data: StudentInput) {
    return this.http.post<Prediction>('/api/predictions', { studentName, data });
  }
  list(page: number, size = 20) {
    return this.http.get<Page>('/api/predictions', { params: { page, size } });
  }
  get(id: string) {
    return this.http.get<Prediction>(`/api/predictions/${encodeURIComponent(id)}`);
  }
  delete(id: number) {
    return this.http.delete<void>(`/api/predictions/${id}`);
  }
  stats() {
    return this.http.get<Stats>('/api/stats');
  }
}
