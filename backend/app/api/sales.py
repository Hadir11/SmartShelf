
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import pandas as pd
from io import BytesIO
from app.database.db import get_db
from app.models.models import Sale, Product
from app.schemas.schemas import SaleCreate, SaleOut

router = APIRouter(prefix="/api/sales", tags=["sales"])

@router.get("/", response_model=List[SaleOut])
def list_sales(product_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(Sale)
    if product_id:
        q = q.filter(Sale.product_id == product_id)
    return q.order_by(Sale.date.desc()).limit(500).all()

@router.post("/", response_model=SaleOut)
def create_sale(payload: SaleCreate, db: Session = Depends(get_db)):
    if not db.query(Product).get(payload.product_id):
        raise HTTPException(status_code=404, detail="Produit introuvable")
    s = Sale(**payload.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.post("/import-csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    try:
        df = pd.read_csv(BytesIO(content))
    except Exception:
        df = pd.read_excel(BytesIO(content))
    # expected columns: date,product,quantity_sold (or French variants)
    cols = {c.lower().strip(): c for c in df.columns}
    def col(*names):
        for n in names:
            if n in cols: return cols[n]
        return None
    date_c = col('date')
    prod_c = col('product', 'produit', 'category', 'categorie')
    qty_c = col('quantity_sold', 'quantite_vendue', 'quantity', 'quantite')
    if not (date_c and prod_c and qty_c):
        raise HTTPException(status_code=400, detail="Colonnes attendues: date, product/produit, quantity_sold/quantite_vendue")
    df[date_c] = pd.to_datetime(df[date_c]).dt.date
    df[qty_c] = pd.to_numeric(df[qty_c], errors='coerce').fillna(0).astype(int)
    inserted = 0
    for _, row in df.iterrows():
        name = str(row[prod_c]).strip()
        product = db.query(Product).filter((Product.name == name) | (Product.category == name)).first()
        if not product:
            # auto create product with category=name
            cat = name if name in ['Bouteilles','Canettes','Boîtes'] else name
            product = Product(name=name, category=cat, current_stock=0, min_quantity=5)
            db.add(product)
            db.commit()
            db.refresh(product)
        db.add(Sale(product_id=product.id, date=row[date_c], quantity_sold=int(row[qty_c])))
        inserted += 1
    db.commit()
    return {"inserted": inserted}

@router.get("/stats")
def sales_stats(db: Session = Depends(get_db)):
    rows = db.query(Sale).all()
    if not rows:
        return {"by_product": [], "daily": [], "top_products": []}
    data = [{"date": s.date, "product_id": s.product_id, "quantity_sold": s.quantity_sold} for s in rows]
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    # join product names
    products = {p.id: p.name for p in db.query(Product).all()}
    df["product"] = df["product_id"].map(products).fillna("Inconnu")
    daily = df.groupby(["date", "product"], as_index=False)["quantity_sold"].sum()
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")
    by_product = df.groupby("product", as_index=False)["quantity_sold"].agg(["sum","mean","count"]).reset_index()
    by_product.columns = ["product","total_sold","avg_daily","records"]
    by_product = by_product.sort_values("total_sold", ascending=False)
    top = by_product.head(5).to_dict(orient="records")
    return {
        "by_product": by_product.to_dict(orient="records"),
        "daily": daily.to_dict(orient="records"),
        "top_products": top
    }

@router.delete("/{sale_id}")
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    s = db.query(Sale).get(sale_id)
    if not s:
        raise HTTPException(status_code=404, detail="Vente introuvable")
    db.delete(s)
    db.commit()
    return {"ok": True}
