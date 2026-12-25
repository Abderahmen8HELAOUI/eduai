import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Api, Prediction, StudentInput, errorMessage } from './api';
import { Result } from './result';

const range = (min: number, max: number) => [Validators.required, Validators.min(min), Validators.max(max)];
const whole = Validators.pattern(/^\d+$/);

@Component({
  selector: 'app-analysis-form',
  imports: [ReactiveFormsModule, Result],
  template: `
    <h1>Analyser un étudiant</h1>
    <div class="split">
      <form [formGroup]="form" (ngSubmit)="submit()">
        <label class="wide">Nom ou identifiant de l'étudiant
          <input formControlName="studentName" autocomplete="off" />
          @if (bad('studentName')) { <span class="error">Indiquez un nom ou un identifiant.</span> }
        </label>
        @for (group of groups; track group.title) {
          <fieldset>
            <legend>{{ group.title }}</legend>
            @for (f of group.fields; track f.key) {
              <label>{{ f.label }}
                <input type="number" [formControlName]="f.key" [min]="f.min" [max]="f.max" [step]="f.step" />
                @if (bad(f.key)) {
                  <span class="error">Entre {{ f.min }} et {{ f.max }}{{ f.step === 1 ? ', nombre entier' : '' }}.</span>
                } @else { <span class="hint">{{ f.min }} à {{ f.max }}</span> }
              </label>
            }
            @if ($last) {
              <label>Difficulté prévue
                <select formControlName="examDifficulty">
                  <option value="Easy">Facile</option><option value="Medium">Moyenne</option><option value="Hard">Difficile</option>
                </select>
              </label>
            }
          </fieldset>
        }
        <button type="submit" [disabled]="loading()">{{ loading() ? 'Analyse en cours…' : 'Analyser' }}</button>
        @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
      </form>
      <section class="panel" aria-live="polite">
        @if (prediction(); as p) { <app-result [prediction]="p" /> }
        @else { <p class="muted">La note estimée, le risque d'échec et les pistes d'amélioration s'afficheront ici.</p> }
      </section>
    </div>
  `,
})
export class AnalysisForm {
  private readonly api = inject(Api);
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly prediction = signal<Prediction | null>(null);

  protected readonly form = inject(NonNullableFormBuilder).group({
    studentName: ['', [Validators.required, Validators.pattern(/\S/), Validators.maxLength(120)]],
    previousExamScore: [65, range(0, 100)],
    attendancePercentage: [85, range(0, 100)],
    timeManagementScore: [75, range(0, 100)],
    studyHoursPerDay: [2.5, range(0, 12)],
    practiceTestsCompleted: [5, [...range(0, 20), whole]],
    examPreparationDays: [14, [...range(0, 30), whole]],
    sleepHours: [7, range(3, 12)],
    stressLevel: [8, [...range(1, 10), whole]],
    examAnxietyLevel: [8, range(1, 10)],
    examDifficulty: ['Medium'],
  });

  protected readonly groups = [
    { title: 'Parcours', fields: [
      { key: 'previousExamScore', label: 'Note au dernier examen', min: 0, max: 100, step: 0.1 },
      { key: 'attendancePercentage', label: 'Présence (%)', min: 0, max: 100, step: 0.1 },
      { key: 'timeManagementScore', label: 'Gestion du temps', min: 0, max: 100, step: 0.1 },
    ] },
    { title: 'Bien-être', fields: [
      { key: 'sleepHours', label: 'Sommeil (h/nuit)', min: 3, max: 12, step: 0.1 },
      { key: 'stressLevel', label: 'Stress', min: 1, max: 10, step: 1 },
      { key: 'examAnxietyLevel', label: 'Anxiété avant examen', min: 1, max: 10, step: 0.1 },
    ] },
    { title: 'Préparation', fields: [
      { key: 'studyHoursPerDay', label: 'Étude (h/jour)', min: 0, max: 12, step: 0.1 },
      { key: 'practiceTestsCompleted', label: 'Examens blancs faits', min: 0, max: 20, step: 1 },
      { key: 'examPreparationDays', label: 'Jours de préparation', min: 0, max: 30, step: 1 },
    ] },
  ];

  protected bad(key: string): boolean {
    const c = this.form.get(key);
    return !!c && c.invalid && c.touched;
  }

  protected submit(): void {
    this.form.markAllAsTouched();
    if (this.form.invalid || this.loading()) return;
    const { studentName, ...data } = this.form.getRawValue();
    this.loading.set(true);
    this.error.set('');
    this.api.create(studentName, data satisfies StudentInput).subscribe({
      next: (p) => { this.prediction.set(p); this.loading.set(false); },
      error: (e: HttpErrorResponse) => { this.error.set(errorMessage(e)); this.loading.set(false); },
    });
  }
}
