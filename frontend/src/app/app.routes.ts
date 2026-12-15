
import { Routes } from '@angular/router';
import { DashboardComponent } from './pages/dashboard/dashboard.component';
import { ProductsComponent } from './pages/products/products.component';
import { DetectionComponent } from './pages/detection/detection.component';
import { ForecastingComponent } from './pages/forecasting/forecasting.component';

export const routes: Routes = [
  { path: '', component: DashboardComponent },
  { path: 'products', component: ProductsComponent },
  { path: 'detection', component: DetectionComponent },
  { path: 'forecasting', component: ForecastingComponent },
  { path: '**', redirectTo: '' }
];
