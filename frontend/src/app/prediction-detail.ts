import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Api, Prediction, errorMessage } from './api';
import { Result } from './result';

@Component({
  selector: 'app-prediction-detail',
  imports: [Result, RouterLink],
  template: `
    <p><a routerLink="/historique">Retour à l'historique</a></p>
    @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    @if (prediction(); as p) { <section class="panel narrow"><app-result [prediction]="p" /></section> }
  `,
})
export class PredictionDetail implements OnInit {
  readonly id = input.required<string>(); // rempli par la route /historique/:id
  private readonly api = inject(Api);
  protected readonly prediction = signal<Prediction | null>(null);
  protected readonly error = signal('');

  ngOnInit(): void {
    this.api.get(this.id()).subscribe({
      next: (p) => this.prediction.set(p),
      error: (e: HttpErrorResponse) => this.error.set(errorMessage(e)),
    });
  }
}
