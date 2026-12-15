
import os, shutil
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.models import Detection, DetectionItem, Product, StockMovement
from app.schemas.schemas import DetectionOut
from app.services.detection_service import analyze_image

router = APIRouter(prefix="/api/detections", tags=["detections"])

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "uploads"))
RESULT_DIR = os.path.join(UPLOAD_DIR, "results")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

@router.get("/", response_model=List[DetectionOut])
def list_detections(db: Session = Depends(get_db)):
    return db.query(Detection).order_by(Detection.created_at.desc()).limit(50).all()

@router.get("/{detection_id}", response_model=DetectionOut)
def get_detection(detection_id: int, db: Session = Depends(get_db)):
    d = db.query(Detection).get(detection_id)
    if not d:
        raise HTTPException(status_code=404, detail="Détection introuvable")
    return d

@router.post("/analyze", response_model=DetectionOut)
async def analyze(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    safe_name = os.path.basename(file.filename or "image.jpg")
    name = f"{ts}_{safe_name}"
    in_path = os.path.join(UPLOAD_DIR, name)
    out_path = os.path.join(RESULT_DIR, f"result_{name}.jpg")

    with open(in_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = analyze_image(in_path, out_path, conf=0.25)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur d'analyse: {e}")

    det = Detection(
        image_path=f"/uploads/{name}",
        result_path=f"/uploads/results/result_{name}.jpg",
        total_items=result["total_items"],
        avg_confidence=result["avg_confidence"],
    )
    db.add(det)
    db.commit()
    db.refresh(det)

    for item in result["items"]:
        # link to product by category (first match)
        product = db.query(Product).filter(Product.category == item["category"]).first()
        di = DetectionItem(
            detection_id=det.id,
            product_id=product.id if product else None,
            label=item["label"],
            category=item["category"],
            count=item["count"],
            confidence=item["confidence"],
        )
        db.add(di)
        # record a DETECTION movement (info only, no stock overwrite)
        if product and item["count"] > 0:
            db.add(StockMovement(product_id=product.id, type="DETECTION", quantity=item["count"],
                                 note=f"Détection #{det.id}: {item['count']} {item['category']} (confiance {item['confidence']})"))
    db.commit()
    db.refresh(det)
    return det
