import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Product, Detection, Sale, Movement, Recommendation } from '../models';

const API = 'http://127.0.0.1:8000';

@Injectable({ providedIn: 'root' })
export class ApiService {
  constructor(private http: HttpClient) {}

  // products
  getProducts(): Observable<Product[]> { return this.http.get<Product[]>(`${API}/api/products/`); }
  createProduct(p: Partial<Product>): Observable<Product> { return this.http.post<Product>(`${API}/api/products/`, p); }
  updateProduct(id: number, p: Partial<Product>): Observable<Product> { return this.http.put<Product>(`${API}/api/products/${id}`, p); }
  deleteProduct(id: number) { return this.http.delete(`${API}/api/products/${id}`); }

  // inventory
  getMovements(): Observable<Movement[]> { return this.http.get<Movement[]>(`${API}/api/inventory/movements`); }
  createMovement(m: any) { return this.http.post(`${API}/api/inventory/movements`, m); }
  getLowStock(): Observable<Product[]> { return this.http.get<Product[]>(`${API}/api/inventory/low-stock`); }

  // detections
  getDetections(): Observable<Detection[]> { return this.http.get<Detection[]>(`${API}/api/detections/`); }
  analyzeImage(file: File): Observable<Detection> {
    const fd = new FormData();
    fd.append('file', file);
    return this.http.post<Detection>(`${API}/api/detections/analyze`, fd);
  }

  // sales
  getSales(productId?: number): Observable<Sale[]> {
    const q = productId ? `?product_id=${productId}` : '';
    return this.http.get<Sale[]>(`${API}/api/sales/${q}`);
  }
  createSale(s: any): Observable<Sale> { return this.http.post<Sale>(`${API}/api/sales/`, s); }
  importSales(file: File) {
    const fd = new FormData();
    fd.append('file', file);
    return this.http.post<any>(`${API}/api/sales/import-csv`, fd);
  }
  getSalesStats(): Observable<any> { return this.http.get<any>(`${API}/api/sales/stats`); }
  deleteSale(id: number) { return this.http.delete(`${API}/api/sales/${id}`); }

  // forecast
  runForecast(payload: any): Observable<any> { return this.http.post<any>(`${API}/api/forecasting/run`, payload); }
  getRecommendations(days = 7): Observable<any> { return this.http.get<any>(`${API}/api/forecasting/recommendations?days_ahead=${days}`); }

  // dashboard
  getSummary(): Observable<any> { return this.http.get<any>(`${API}/api/dashboard/summary`); }
  getOverview(): Observable<any> { return this.http.get<any>(`${API}/api/dashboard/overview`); }

  mediaUrl(path: string): string {
    if (!path) return '';
    if (path.startsWith('http')) return path;
    return API + path;
  }
}
