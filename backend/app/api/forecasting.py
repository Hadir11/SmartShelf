
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date as date_type
from app.database.db import get_db
from app.models.models import Sale, Product, Forecast
from app.schemas.schemas import ForecastRunRequest, ForecastOut
from app.services.forecasting_service import moving_average_forecast, linear_regression_forecast, recommend_restock

router = APIRouter(prefix="/api/forecasting", tags=["forecasting"])

def _sales_rows(db: Session, product_id: int):
    rows = db.query(Sale).filter(Sale.product_id == product_id).order_by(Sale.date.asc()).all()
    return [{"date": r.date, "quantity_sold": r.quantity_sold} for r in rows]

@router.post("/run")
def run_forecast(payload: ForecastRunRequest, db: Session = Depends(get_db)):
    products = db.query(Product).all()
    if payload.product_id:
        products = [p for p in products if p.id == payload.product_id]
    if not products:
        raise HTTPException(status_code=404, detail="Aucun produit")
    results = []
    for p in products:
        rows = _sales_rows(db, p.id)
        if len(rows) < 2:
            results.append({"product_id": p.id, "product": p.name, "error": "Pas assez de données de vente (minimum 2 jours)"})
            continue
        ma = moving_average_forecast(rows, days_ahead=payload.days_ahead, window=payload.window)
        lr = linear_regression_forecast(rows, days_ahead=payload.days_ahead)
        # choose better model by MAE
        chosen = ma if ma["metrics"].get("mae", 999) <= lr["metrics"].get("mae", 999) else lr
        # persist
        for f in chosen["forecast"]:
            db.add(Forecast(product_id=p.id, date=date_type.fromisoformat(f["date"]),
                            predicted_quantity=f["predicted_quantity"], model_name=chosen["model"]))
        db.commit()
        reco = recommend_restock(p.current_stock, chosen["forecast"], payload.days_ahead)
        results.append({
            "product_id": p.id,
            "product": p.name,
            "category": p.category,
            "current_stock": p.current_stock,
            "min_quantity": p.min_quantity,
            "history": chosen["history"],
            "forecast": chosen["forecast"],
            "metrics": chosen["metrics"],
            "model": chosen["model"],
            "avg_daily": chosen.get("avg_daily", 0),
            "recommendation": reco,
            "comparison": {
                "moving_average_mae": ma["metrics"].get("mae"),
                "linear_regression_mae": lr["metrics"].get("mae"),
            }
        })
    return {"results": results, "days_ahead": payload.days_ahead}

@router.get("/recommendations")
def recommendations(days_ahead: int = Query(7, ge=1, le=30), window: int = Query(7, ge=2, le=30), db: Session = Depends(get_db)):
    products = db.query(Product).all()
    recos = []
    for p in products:
        rows = _sales_rows(db, p.id)
        if len(rows) < 2:
            recos.append({"product_id": p.id, "product": p.name, "category": p.category,
                          "current_stock": p.current_stock, "min_quantity": p.min_quantity,
                          "status": "données insuffisantes", "recommended_order": 0, "demand_forecast": None})
            continue
        ma = moving_average_forecast(rows, days_ahead=days_ahead, window=window)
        reco = recommend_restock(p.current_stock, ma["forecast"], days_ahead)
        recos.append({"product_id": p.id, "product": p.name, "category": p.category,
                      "min_quantity": p.min_quantity, **reco, "avg_daily": ma.get("avg_daily", 0)})
    # sort: items to order first
    recos.sort(key=lambda x: (0 if x.get("recommended_order", 0) > 0 else 1, -x.get("recommended_order", 0)))
    return {"recommendations": recos, "days_ahead": days_ahead}
