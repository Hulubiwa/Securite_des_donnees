import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Draw {
  id: string;
  journal_label: string;
  R_hex: string;
  status: string;
  created_at: string;
  draw_date?: string | null;
  gold_price?: number | null;
  J?: string | null;
  G?: number[] | null;
  D_hex?: string | null;
}

export interface VerifyResult {
  valid: boolean;
  h_D_equals_R: boolean;
  g_matches: boolean;
  R_hex_computed?: string;
  G_recomputed?: number[];
  error?: string;
  J_used?: string;
}

/** Construction canonique identique au backend (j_builder.build_j_from_gold_date). */
export function buildJFromGoldDate(dateStr: string, goldPrice: number): string {
  const d = dateStr.trim();
  let gpStr: string;
  if (Number.isInteger(goldPrice)) {
    gpStr = String(Math.trunc(goldPrice));
  } else {
    gpStr = Number(goldPrice).toFixed(10).replace(/\.?0+$/, '');
  }
  return `gold_price=${gpStr}|date=${d}`;
}

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);
  private base = '/api';

  listDraws(): Observable<Draw[]> {
    return this.http.get<Draw[]>(`${this.base}/draws`);
  }

  veille(journalLabel: string): Observable<Draw> {
    return this.http.post<Draw>(`${this.base}/draws`, { journal_label: journalLabel });
  }

  jourJ(drawId: string, date: string, goldPrice: number): Observable<Draw> {
    return this.http.post<Draw>(`${this.base}/draws/${drawId}/jour-j`, {
      date: date.trim(),
      gold_price: goldPrice,
    });
  }

  reveal(drawId: string): Observable<Draw> {
    return this.http.post<Draw>(`${this.base}/draws/${drawId}/reveal`, {});
  }

  verify(body: {
    R_hex: string;
    D_hex: string;
    G: number[];
    J?: string;
    date?: string;
    gold_price?: number;
  }): Observable<VerifyResult> {
    return this.http.post<VerifyResult>(`${this.base}/verify`, body);
  }
}
