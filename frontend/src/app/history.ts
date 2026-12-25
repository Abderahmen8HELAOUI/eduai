import { DatePipe, DecimalPipe, PercentPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Api, Page, PredictionSummary, RISK_LABEL, errorMessage } from './api';

@Component({
  selector: 'app-history',
  imports: [DatePipe, DecimalPipe, PercentPipe, RouterLink],
  template: `
    <h1>Historique</h1>
    @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    @if (page(); as p) {
      @if (p.total === 0) {
        <p>Aucune analyse pour l'instant. <a routerLink="/">Analyser un étudiant</a></p>
      } @else {
        <div class="scroll"><table>
          <thead><tr><th>Étudiant</th><th>Date</th><th class="num">Note estimée</th><th class="num">Prob. d'échec</th>
            <th>Risque</th><th>Profil</th><th><span class="sr">Actions</span></th></tr></thead>
          <tbody>
            @for (r of p.items; track r.id) {
              <tr>
                <td><a [routerLink]="['/historique', r.id]">{{ r.studentName }}</a></td>
                <td>{{ r.createdAt | date: 'd MMM y, HH:mm' }}</td>
                <td class="num">{{ r.predictedScore | number: '1.0-0' }}</td>
                <td class="num">{{ r.failProbability | percent }}</td>
                <td><span class="badge" [attr.data-risk]="r.riskLevel">{{ label[r.riskLevel] }}</span></td>
                <td>{{ r.profileName }}</td>
                <td><button class="link" (click)="remove(r)" [attr.aria-label]="'Supprimer ' + r.studentName">Supprimer</button></td>
              </tr>
            }
          </tbody>
        </table></div>
        <div class="pager">
          <button class="link" [disabled]="p.page === 0" (click)="load(p.page - 1)">Précédent</button>
          <span>{{ p.page * p.size + 1 }} à {{ p.page * p.size + p.items.length }} sur {{ p.total }}</span>
          <button class="link" [disabled]="(p.page + 1) * p.size >= p.total" (click)="load(p.page + 1)">Suivant</button>
        </div>
      }
    }
  `,
})
export class History {
  private readonly api = inject(Api);
  protected readonly page = signal<Page | null>(null);
  protected readonly error = signal('');
  protected readonly label = RISK_LABEL;

  constructor() {
    this.load(0);
  }

  protected load(page: number): void {
    this.api.list(page).subscribe({
      next: (p) => { this.error.set(''); this.page.set(p); },
      error: (e: HttpErrorResponse) => this.error.set(errorMessage(e)),
    });
  }

  protected remove(r: PredictionSummary): void {
    if (!confirm(`Supprimer définitivement l'analyse de ${r.studentName} ?`)) return;
    const p = this.page()!;
    const target = p.items.length === 1 && p.page > 0 ? p.page - 1 : p.page;
    this.api.delete(r.id).subscribe({
      next: () => this.load(target),
      error: (e: HttpErrorResponse) => this.error.set(errorMessage(e)),
    });
  }
}
