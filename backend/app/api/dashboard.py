
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from app.database.db import get_db
from app.models.models import Product, Detection, Sale
from app.schemas.schemas import DashboardSummary

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=DashboardSummary)
def summary(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    total_products = len(products)
    total_stock = sum(p.current_stock for p in products)
    low_stock = [p for p in products if p.current_stock <= p.min_quantity]
    detections_count = db.query(Detection).count()
    since = date.today() - timedelta(days=30)
    total_sales_30d = db.query(func.coalesce(func.sum(Sale.quantity_sold), 0)).filter(Sale.date >= since).scalar() or 0
    # products to reorder: simple heuristic current_stock <= min_quantity
    return DashboardSummary(
        total_products=total_products,
        total_stock=total_stock,
        low_stock_count=len(low_stock),
        detections_count=detections_count,
        total_sales_30d=int(total_sales_30d),
        products_to_reorder=len(low_stock),
    )

@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    stock_by_category = {}
    for p in products:
        stock_by_category[p.category] = stock_by_category.get(p.category, 0) + p.current_stock
    # recent detections
    recent = db.query(Detection).order_by(Detection.created_at.desc()).limit(5).all()
    # sales last 14 days
    since = date.today() - timedelta(days=14)
    sales = db.query(Sale).filter(Sale.date >= since).all()
    sales_by_day = {}
    for s in sales:
        k = s.date.isoformat()
        sales_by_day[k] = sales_by_day.get(k, 0) + s.quantity_sold
    sales_series = [{"date": k, "quantity_sold": v} for k, v in sorted(sales_by_day.items())]
    return {
        "stock_by_category": [{"category": k, "quantity": v} for k, v in stock_by_category.items()],
        "recent_detections": [
            {"id": d.id, "created_at": d.created_at.isoformat(), "total_items": d.total_items, "avg_confidence": d.avg_confidence, "result_path": d.result_path}
            for d in recent
        ],
        "sales_series": sales_series,
        "low_stock": [{"id": p.id, "name": p.name, "category": p.category, "current_stock": p.current_stock, "min_quantity": p.min_quantity}
                      for p in products if p.current_stock <= p.min_quantity]
    }
