import { Routes } from '@angular/router';
import { AnalysisForm } from './analysis-form';
import { Dashboard } from './dashboard';
import { History } from './history';
import { PredictionDetail } from './prediction-detail';

export const routes: Routes = [
  { path: '', component: AnalysisForm, title: 'Nouvelle analyse | EduAI' },
  { path: 'historique', component: History, title: 'Historique | EduAI' },
  { path: 'historique/:id', component: PredictionDetail, title: 'Analyse | EduAI' },
  { path: 'suivi', component: Dashboard, title: 'Suivi | EduAI' },
  { path: '**', redirectTo: '' },
];
