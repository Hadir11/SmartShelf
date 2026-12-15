
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.models import Product, StockMovement
from app.schemas.schemas import ProductCreate, ProductUpdate, ProductOut, StockMovementCreate, StockMovementOut

router = APIRouter(prefix="/api/products", tags=["products"])

@router.get("/", response_model=List[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).order_by(Product.id).all()

@router.post("/", response_model=ProductOut)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    existing = db.query(Product).filter(Product.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Un produit avec ce nom existe déjà")
    p = Product(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    if p.current_stock > 0:
        db.add(StockMovement(product_id=p.id, type="IN", quantity=p.current_stock, note="Stock initial"))
        db.commit()
    return p

@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).get(product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    return p

@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
    p = db.query(Product).get(product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    data = payload.model_dump(exclude_unset=True)
    if "current_stock" in data and data["current_stock"] != p.current_stock:
        diff = data["current_stock"] - p.current_stock
        db.add(StockMovement(product_id=p.id, type="ADJUST", quantity=diff, note="Ajustement manuel"))
    for k, v in data.items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p

@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).get(product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    db.delete(p)
    db.commit()
    return {"ok": True}
