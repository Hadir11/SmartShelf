
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database.db import Base, engine, SessionLocal
from app.models.models import Product, Sale
from app.api import products, inventory, detections, sales, forecasting, dashboard
from datetime import date, timedelta
import random

def seed_data():
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            defaults = [
                Product(name="Bouteilles d'eau", category="Bouteilles", unit="unité", min_quantity=10, current_stock=20),
                Product(name="Canettes soda", category="Canettes", unit="unité", min_quantity=10, current_stock=15),
                Product(name="Boîtes conserve", category="Boîtes", unit="unité", min_quantity=8, current_stock=12),
            ]
            db.add_all(defaults)
            db.commit()
            for p in defaults:
                db.refresh(p)
            # generate 30 days of sales
            random.seed(42)
            today = date.today()
            base = {"Bouteilles": 14, "Canettes": 9, "Boîtes": 6}
            trend = {"Bouteilles": 0.15, "Canettes": 0.25, "Boîtes": 0.05}
            for p in defaults:
                b = base.get(p.category, 8)
                t = trend.get(p.category, 0.1)
                for i in range(30, 0, -1):
                    d = today - timedelta(days=i)
                    # slight upward trend + weekend bump + noise
                    weekend = 3 if d.weekday() >= 5 else 0
                    qty = max(1, int(b + t * (30 - i) + weekend + random.randint(-2, 3)))
                    db.add(Sale(product_id=p.id, date=d, quantity_sold=qty))
            db.commit()
            print("Seed data inserted")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_data()
    yield

app = FastAPI(title="SmartShelf API", version="1.0.0", description="SmartShelf - Intelligent Inventory Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "http://localhost:4201"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(detections.router)
app.include_router(sales.router)
app.include_router(forecasting.router)
app.include_router(dashboard.router)

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "SmartShelf"}
