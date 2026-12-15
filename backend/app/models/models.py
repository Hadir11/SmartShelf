
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.db import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    category = Column(String, index=True, nullable=False)  # Bouteilles/Canettes/Boîtes
    unit = Column(String, default="unité")
    min_quantity = Column(Integer, default=5)
    current_stock = Column(Integer, default=0)  # stock physique enregistré
    created_at = Column(DateTime, default=datetime.utcnow)

    movements = relationship("StockMovement", back_populates="product", cascade="all,delete")
    detection_items = relationship("DetectionItem", back_populates="product")
    sales = relationship("Sale", back_populates="product", cascade="all,delete")
    forecasts = relationship("Forecast", back_populates="product", cascade="all,delete")

class StockMovement(Base):
    __tablename__ = "stock_movements"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    type = Column(String, nullable=False)  # IN / OUT / ADJUST / DETECTION
    quantity = Column(Integer, nullable=False)
    note = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    product = relationship("Product", back_populates="movements")

class Detection(Base):
    __tablename__ = "detections"
    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    result_path = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    total_items = Column(Integer, default=0)
    avg_confidence = Column(Float, default=0.0)
    items = relationship("DetectionItem", back_populates="detection", cascade="all,delete")

class DetectionItem(Base):
    __tablename__ = "detection_items"
    id = Column(Integer, primary_key=True, index=True)
    detection_id = Column(Integer, ForeignKey("detections.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    label = Column(String, nullable=False)       # label détecté (bottle/can/box)
    category = Column(String, nullable=False)    # catégorie métier
    count = Column(Integer, default=0)
    confidence = Column(Float, default=0.0)
    detection = relationship("Detection", back_populates="items")
    product = relationship("Product", back_populates="detection_items")

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    quantity_sold = Column(Integer, nullable=False)
    product = relationship("Product", back_populates="sales")

class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    date = Column(Date, nullable=False)
    predicted_quantity = Column(Float, nullable=False)
    model_name = Column(String, default="moving_average")
    created_at = Column(DateTime, default=datetime.utcnow)
    product = relationship("Product", back_populates="forecasts")
