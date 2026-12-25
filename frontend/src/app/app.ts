import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <header>
      <a class="brand" routerLink="/">EduAI</a>
      <nav aria-label="Navigation principale">
        <a routerLink="/" routerLinkActive="on" [routerLinkActiveOptions]="{ exact: true }">Nouvelle analyse</a>
        <a routerLink="/historique" routerLinkActive="on">Historique</a>
        <a routerLink="/suivi" routerLinkActive="on">Suivi</a>
      </nav>
    </header>
    <main><router-outlet /></main>
  `,
})
export class App {}
