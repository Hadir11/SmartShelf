import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { Product, Sale, Recommendation } from '../../models';

@Component({
  selector: 'app-forecasting',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './forecasting.component.html',
  styleUrl: './forecasting.component.css'
})
export class ForecastingComponent implements OnInit {
  products: Product[] = [];
  sales: Sale[] = [];
  stats: any = null;
  forecastResults: any[] = [];
  recommendations: Recommendation[] = [];
  daysAhead = 7;
  window = 7;
  loading = false; msg = ''; err = '';
  saleForm: any = { product_id: null, date: new Date().toISOString().slice(0, 10), quantity_sold: 1 };
  chartData: any[] = [];
  constructor(public api: ApiService) {}

  ngOnInit() { this.load(); }

  load() {
    this.api.getProducts().subscribe({ next: p => { this.products = p; if (p.length && !this.saleForm.product_id) this.saleForm.product_id = p[0].id; } });
    this.api.getSales().subscribe({ next: s => this.sales = s.slice(0, 20) });
    this.api.getSalesStats().subscribe({ next: st => { this.stats = st; this.buildChart(); } });
    this.api.getRecommendations(this.daysAhead).subscribe({ next: r => this.recommendations = r.recommendations || [] });
  }

  buildChart() {
    const daily = this.stats?.daily || [];
    const map: any = {};
    for (const d of daily) { map[d.date] = (map[d.date] || 0) + d.quantity_sold; }
    this.chartData = Object.keys(map).sort().slice(-14).map(k => ({ date: k.slice(5), value: map[k] }));
  }
  maxChart() { return Math.max(1, ...this.chartData.map(d => d.value)); }
  barH(v: number) { return Math.max(4, Math.round((v / this.maxChart()) * 140)); }

  addSale() {
    this.err = ''; this.msg = '';
    this.api.createSale({ ...this.saleForm, quantity_sold: Number(this.saleForm.quantity_sold) }).subscribe({
      next: () => { this.msg = 'Vente enregistrée.'; this.load(); },
      error: e => this.err = e?.error?.detail || 'Erreur'
    });
  }
  onImport(ev: Event) {
    const input = ev.target as HTMLInputElement;
    const f = input.files?.[0];
    if (!f) return;
    this.err = ''; this.msg = '';
    this.api.importSales(f).subscribe({
      next: r => { this.msg = `${r.inserted} lignes importées.`; this.load(); input.value = ''; },
      error: e => { this.err = e?.error?.detail || 'Import impossible.'; input.value = ''; }
    });
  }
  run() {
    this.loading = true; this.err = ''; this.msg = '';
    this.api.runForecast({ days_ahead: Number(this.daysAhead), window: Number(this.window) }).subscribe({
      next: r => { this.forecastResults = r.results || []; this.loading = false; this.load(); this.msg = 'Prévisions calculées.'; },
      error: e => { this.loading = false; this.err = e?.error?.detail || 'Erreur de prévision (vérifiez les ventes).'; }
    });
  }
  productName(id: number) { return this.products.find(p => p.id === id)?.name || ('#' + id); }
  maxForecast(res: any) {
    const vals = [...(res.history || []).map((h: any) => h.quantity_sold || 0), ...(res.forecast || []).map((f: any) => f.predicted_quantity || 0)];
    return Math.max(1, ...vals);
  }
  hVal(v: number, max: number) { return Math.max(3, Math.round((v / max) * 120)); }
}
