import { DecimalPipe, PercentPipe } from '@angular/common';
import { Component, input } from '@angular/core';
import { Prediction, RISK_LABEL } from './api';

/** Résultat d'une analyse, partagé par le formulaire et l'historique. */
@Component({
  selector: 'app-result',
  imports: [DecimalPipe, PercentPipe],
  template: `
    @let a = prediction().analysis;
    <h2>{{ prediction().studentName }}</h2>
    <div class="headline">
      <p class="score">{{ a.predictedScore | number: '1.0-0' }}<small>/100</small></p>
      <div>
        <span class="badge" [attr.data-risk]="a.riskLevel">{{ label[a.riskLevel] }}</span>
        <p class="muted">Probabilité d'échec : {{ a.failProbability | percent }}</p>
      </div>
    </div>

    <div class="scale" aria-hidden="true">
      <div class="track">
        <span class="range" [style.left.%]="a.scoreLow" [style.width.%]="a.scoreHigh - a.scoreLow"></span>
        <span class="point" [style.left.%]="a.predictedScore"></span>
        <span class="pass"></span>
      </div>
      <div class="ticks"><span>0</span><span>50, seuil de réussite</span><span>100</span></div>
    </div>
    <p class="muted">
      Dans 8 cas sur 10, la note réelle tombe entre {{ a.scoreLow | number: '1.0-0' }} et {{ a.scoreHigh | number: '1.0-0' }}.
    </p>

    <h3>Profil : {{ a.profile.name }}</h3>
    <p>{{ a.profile.description }}</p>

    <h3>Pistes d'amélioration</h3>
    @for (r of a.recommendations; track r.lever) {
      <div class="reco">
        <div>
          <strong>{{ r.label }}</strong>
          <span class="muted"> {{ r.current | number }} → {{ r.target | number }} {{ r.unit }}</span>
          <p>{{ r.advice }}</p>
        </div>
        <span class="gain">+{{ r.gain | number: '1.1-1' }} pts</span>
      </div>
    } @empty {
      <p>Aucun levier ne ressort nettement : les habitudes actuelles sont déjà solides.</p>
    }
    @if (a.recommendations.length) {
      <p class="muted">
        Toutes ces pistes réunies : environ {{ a.potentialScore | number: '1.0-0' }}/100 selon le modèle.
        C'est une estimation statistique, pas une promesse.
      </p>
    }
  `,
})
export class Result {
  readonly prediction = input.required<Prediction>();
  protected readonly label = RISK_LABEL;
}
