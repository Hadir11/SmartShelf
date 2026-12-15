
export interface Product {
  id: number; name: string; category: string; unit: string;
  min_quantity: number; current_stock: number; created_at: string;
}
export interface DetectionItem { id:number; label:string; category:string; count:number; confidence:number; product_id?:number; }
export interface Detection {
  id:number; image_path:string; result_path:string; created_at:string;
  total_items:number; avg_confidence:number; items:DetectionItem[];
}
export interface Sale { id:number; product_id:number; date:string; quantity_sold:number; }
export interface Movement { id:number; product_id:number; type:string; quantity:number; note:string; created_at:string; }
export interface Recommendation {
  product_id:number; product:string; category:string; current_stock:number; min_quantity:number;
  demand_forecast:number|null; recommended_order:number; status:string; avg_daily?:number; days_ahead?:number;
}
