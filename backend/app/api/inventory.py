
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.models import Product, StockMovement
from app.schemas.schemas import StockMovementCreate, StockMovementOut, ProductOut

router = APIRouter(prefix="/api/inventory", tags=["inventory"])

@router.get("/movements", response_model=List[StockMovementOut])
def list_movements(db: Session = Depends(get_db)):
    return db.query(StockMovement).order_by(StockMovement.created_at.desc()).limit(200).all()

@router.post("/movements", response_model=StockMovementOut)
def create_movement(payload: StockMovementCreate, db: Session = Depends(get_db)):
    product = db.query(Product).get(payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    if payload.type not in ("IN", "OUT", "ADJUST"):
        raise HTTPException(status_code=400, detail="Type invalide (IN/OUT/ADJUST)")
    m = StockMovement(**payload.model_dump())
    db.add(m)
    if payload.type == "IN":
        product.current_stock += abs(payload.quantity)
    elif payload.type == "OUT":
        product.current_stock = max(0, product.current_stock - abs(payload.quantity))
    else:
        product.current_stock = max(0, product.current_stock + payload.quantity)
    db.commit()
    db.refresh(m)
    return m

@router.get("/low-stock", response_model=List[ProductOut])
def low_stock(db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.current_stock <= Product.min_quantity).order_by(Product.current_stock.asc()).all()
