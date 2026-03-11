import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet],
  template: `
    <div class="layout">
      <header class="header">
        <div class="header-inner">
          <h1>Loto vérifiable</h1>
          <p class="subtitle">Protocole de engagement — SHA-256 · vérification publique</p>
        </div>
      </header>
      <main class="main">
        <router-outlet />
      </main>
      <footer class="footer">
        <span>M2 Sécurité — démonstration académique</span>
      </footer>
    </div>
  `,
  styles: [`
    .layout { min-height: 100vh; display: flex; flex-direction: column; }
    .header {
      background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
      color: #e2e8f0;
      padding: 1.5rem 2rem;
      border-bottom: 1px solid #334155;
    }
    .header-inner { max-width: 960px; margin: 0 auto; }
    h1 { font-size: 1.5rem; font-weight: 700; margin: 0 0 0.25rem 0; letter-spacing: -0.02em; }
    .subtitle { margin: 0; font-size: 0.9rem; opacity: 0.85; }
    .main { flex: 1; max-width: 960px; width: 100%; margin: 0 auto; padding: 2rem; }
    .footer {
      padding: 1rem 2rem;
      text-align: center;
      font-size: 0.8rem;
      color: #64748b;
      border-top: 1px solid #e2e8f0;
    }
  `],
})
export class AppComponent {}
