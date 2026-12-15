
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, ConfigDict

class ProductBase(BaseModel):
    name: str
    category: str
    unit: str = "unité"
    min_quantity: int = 5
    current_stock: int = 0

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    min_quantity: Optional[int] = None
    current_stock: Optional[int] = None

class ProductOut(ProductBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class StockMovementCreate(BaseModel):
    product_id: int
    type: str  # IN/OUT/ADJUST
    quantity: int
    note: str = ""

class StockMovementOut(BaseModel):
    id: int
    product_id: int
    type: str
    quantity: int
    note: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class DetectionItemOut(BaseModel):
    id: int
    label: str
    category: str
    count: int
    confidence: float
    product_id: Optional[int] = None
    model_config = ConfigDict(from_attributes=True)

class DetectionOut(BaseModel):
    id: int
    image_path: str
    result_path: str
    created_at: datetime
    total_items: int
    avg_confidence: float
    items: List[DetectionItemOut] = []
    model_config = ConfigDict(from_attributes=True)

class SaleBase(BaseModel):
    product_id: int
    date: date
    quantity_sold: int

class SaleCreate(SaleBase):
    pass

class SaleOut(SaleBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class ForecastOut(BaseModel):
    id: int
    product_id: int
    date: date
    predicted_quantity: float
    model_name: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ForecastRunRequest(BaseModel):
    product_id: Optional[int] = None
    days_ahead: int = 7
    window: int = 7

class DashboardSummary(BaseModel):
    total_products: int
    total_stock: int
    low_stock_count: int
    detections_count: int
    total_sales_30d: int
    products_to_reorder: int
