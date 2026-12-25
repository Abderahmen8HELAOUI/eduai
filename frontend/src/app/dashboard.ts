import { DecimalPipe, PercentPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Api, GroupCount, RISK_LABEL, Stats, errorMessage } from './api';

const RISK_ORDER = ['ELEVE', 'MODERE', 'FAIBLE'];

@Component({
  selector: 'app-dashboard',
  imports: [DecimalPipe, PercentPipe, RouterLink],
  template: `
    <h1>Suivi</h1>
    @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    @if (stats(); as s) {
      @if (s.total === 0) {
        <p>Le suivi apparaîtra après la première analyse. <a routerLink="/">Analyser un étudiant</a></p>
      } @else {
        <p class="lead">
          <strong>{{ s.atRisk }}</strong> analyse(s) sur <strong>{{ s.total }}</strong> signalent un risque d'échec.
          Note estimée moyenne : <strong>{{ s.averageScore | number: '1.0-1' }}/100</strong>.
        </p>
        <div class="split">
          @for (block of blocks(s); track block.title) {
            <section class="panel">
              <h2>{{ block.title }}</h2>
              @for (g of block.rows; track g.name) {
                <div class="bar">
                  <span>{{ label[g.name] ?? g.name }}</span>
                  <span class="muted">{{ g.count }} ({{ g.count / s.total | percent }})</span>
                  <div class="fill"><span [attr.data-risk]="g.name" [style.width.%]="(100 * g.count) / s.total"></span></div>
                </div>
              }
            </section>
          }
        </div>
      }
    }
  `,
})
export class Dashboard {
  protected readonly stats = signal<Stats | null>(null);
  protected readonly error = signal('');
  protected readonly label = RISK_LABEL;

  constructor() {
    inject(Api).stats().subscribe({
      next: (s) => this.stats.set(s),
      error: (e: HttpErrorResponse) => this.error.set(errorMessage(e)),
    });
  }

  protected blocks(s: Stats): { title: string; rows: GroupCount[] }[] {
    return [
      { title: 'Niveau de risque', rows: [...s.byRisk].sort((a, b) => RISK_ORDER.indexOf(a.name) - RISK_ORDER.indexOf(b.name)) },
      { title: "Profils d'apprentissage", rows: [...s.byProfile].sort((a, b) => b.count - a.count) },
    ];
  }
}
