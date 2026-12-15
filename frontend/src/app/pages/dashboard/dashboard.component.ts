
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.css'
})
export class DashboardComponent implements OnInit {
  summary: any = null;
  overview: any = null;
  recommendations: any[] = [];
  loading = true;
  error = '';

  constructor(public api: ApiService) {}
  ngOnInit() { this.load(); }
  load() {
    this.loading = true; this.error='';
    this.api.getSummary().subscribe({ next: s => { this.summary = s; this.loading = false; }, error: e => { this.error = 'API inaccessible. Lancez le backend FastAPI (port 8000).'; this.loading=false; } });
    this.api.getOverview().subscribe({ next: o => this.overview = o, error: () => {} });
    this.api.getRecommendations(7).subscribe({ next: r => this.recommendations = (r.recommendations||[]).slice(0,3), error: () => {} });
  }
  maxStock(): number {
    const arr = this.overview?.stock_by_category || [];
    return Math.max(1, ...arr.map((x:any)=>x.quantity));
  }
  maxSale(): number {
    const arr = this.overview?.sales_series || [];
    return Math.max(1, ...arr.map((x:any)=>x.quantity_sold));
  }
  barH(v:number,max:number): number { return Math.max(4, Math.round((v/max)*140)); }
}
