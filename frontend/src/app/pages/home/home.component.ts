import { Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService, Draw, VerifyResult, buildJFromGoldDate } from '../../api.service';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './home.component.html',
  styleUrl: './home.component.css',
})
export class HomeComponent implements OnInit {
  private api = inject(ApiService);

  journalLabel = '';
  drawDate = '';
  goldPrice: number | null = null;
  draws = signal<Draw[]>([]);
  selected = signal<Draw | null>(null);
  verifyResult = signal<VerifyResult | null>(null);
  error = signal<string | null>(null);
  loading = signal(false);

  verifyR = '';
  verifyD = '';
  verifyDate = '';
  verifyGoldPrice: number | null = null;
  verifyG = '';

  ngOnInit() {
    this.refresh();
  }

  refresh() {
    this.api.listDraws().subscribe({
      next: (d) => this.draws.set(d),
      error: () => this.error.set('API indisponible — lancez le backend.'),
    });
  }

  veille() {
    if (!this.journalLabel.trim()) return;
    this.loading.set(true);
    this.error.set(null);
    this.api.veille(this.journalLabel.trim()).subscribe({
      next: (d) => {
        this.selected.set(d);
        this.refresh();
        this.loading.set(false);
      },
      error: (e) => {
        this.error.set(e.error?.detail || 'Erreur veille');
        this.loading.set(false);
      },
    });
  }

  jourJ() {
    const draw = this.selected();
    if (!draw || !this.drawDate.trim() || this.goldPrice == null || this.goldPrice <= 0) return;
    this.loading.set(true);
    this.api.jourJ(draw.id, this.drawDate.trim(), this.goldPrice).subscribe({
      next: (d) => {
        this.selected.set(d);
        this.refresh();
        this.loading.set(false);
      },
      error: (e) => {
        this.error.set(e.error?.detail || 'Erreur jour J');
        this.loading.set(false);
      },
    });
  }

  reveal() {
    const draw = this.selected();
    if (!draw) return;
    this.loading.set(true);
    this.api.reveal(draw.id).subscribe({
      next: (d) => {
        this.selected.set(d);
        this.refresh();
        this.loading.set(false);
      },
      error: (e) => {
        this.error.set(e.error?.detail || 'Erreur révélation');
        this.loading.set(false);
      },
    });
  }

  selectDraw(d: Draw) {
    this.selected.set(d);
    if (d.draw_date) this.drawDate = d.draw_date;
    if (d.gold_price != null) this.goldPrice = d.gold_price;
    this.verifyResult.set(null);
  }

  runVerify() {
    const Gnums = this.verifyG.split(/[\s,]+/).map((s) => parseInt(s, 10)).filter((n) => !isNaN(n));
    if (Gnums.length !== 6) {
      this.error.set('G doit contenir 6 numéros (ex: 3 12 18 25 33 41)');
      return;
    }
    const payload: Parameters<ApiService['verify']>[0] = {
      R_hex: this.verifyR.trim(),
      D_hex: this.verifyD.trim().replace(/\s/g, ''),
      G: Gnums,
    };
    if (this.verifyDate.trim() && this.verifyGoldPrice != null && this.verifyGoldPrice > 0) {
      payload.date = this.verifyDate.trim();
      payload.gold_price = this.verifyGoldPrice;
    } else {
      this.error.set('Saisir date (YYYY-MM-DD) et prix de l\'or pour reconstruire J');
      return;
    }
    this.api.verify(payload).subscribe({
      next: (r) => {
        this.verifyResult.set(r);
        this.error.set(null);
      },
      error: () => this.error.set('Vérification échouée'),
    });
  }

  fillVerifyFromSelected() {
    const d = this.selected();
    if (!d || !d.D_hex || !d.G) return;
    this.verifyR = d.R_hex;
    this.verifyD = d.D_hex;
    this.verifyG = d.G.join(' ');
    if (d.draw_date) this.verifyDate = d.draw_date;
    if (d.gold_price != null) this.verifyGoldPrice = d.gold_price;
  }

  /** Affichage pédagogique : J reconstruit côté client (doit matcher le serveur). */
  jPreview(): string {
    if (!this.drawDate.trim() || this.goldPrice == null) return '—';
    try {
      return buildJFromGoldDate(this.drawDate, this.goldPrice);
    } catch {
      return '—';
    }
  }
}
