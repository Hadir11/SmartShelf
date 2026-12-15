
import os
from collections import Counter
from typing import Dict, List

import cv2
from ultralytics import YOLO

LABEL_TO_CATEGORY = {
    "bottle": "Bouteilles",
    "wine glass": "Bouteilles",
    "cup": "Canettes",
    "can": "Canettes",
    "bowl": "Boîtes",
    "book": "Boîtes",
    "suitcase": "Boîtes",
    "box": "Boîtes",
    "vase": "Bouteilles",
    "refrigerator": "Boîtes",
}
TARGET_CATEGORIES = ["Bouteilles", "Canettes", "Boîtes"]
_model = None

def _resolve_model_path():
    env = os.environ.get("YOLO_MODEL")
    if env and os.path.exists(env):
        return env
    # common local locations
    here = os.path.dirname(__file__)
    candidates = [
        os.path.join(here, "..", "..", "..", "computer-vision", "inference", "yolo26n.pt"),
        os.path.join(here, "..", "..", "..", "computer-vision", "inference", "yolov8n.pt"),
        "yolo26n.pt",
        "yolov8n.pt",
    ]
    for c in candidates:
        c = os.path.abspath(c)
        if os.path.exists(c):
            return c
    return os.environ.get("YOLO_MODEL", "yolo26n.pt")

def get_model():
    global _model
    if _model is None:
        _model = YOLO(_resolve_model_path())
    return _model

def analyze_image(image_path: str, output_path: str, conf: float = 0.25) -> Dict:
    model = get_model()
    results = model(image_path, conf=conf, verbose=False)[0]
    annotated = results.plot()
    cv2.imwrite(output_path, annotated)

    counts = Counter()
    confs: Dict[str, List[float]] = {}
    raw_counts = Counter()
    names = results.names
    for cls, score in zip(results.boxes.cls, results.boxes.conf):
        label = names[int(cls)]
        raw_counts[label] += 1
        category = LABEL_TO_CATEGORY.get(label)
        if category:
            counts[category] += 1
            confs.setdefault(category, []).append(float(score))

    items = []
    for cat in TARGET_CATEGORIES:
        c = counts.get(cat, 0)
        cat_confs = confs.get(cat, [])
        avg = sum(cat_confs) / len(cat_confs) if cat_confs else 0.0
        label = {"Bouteilles": "bottle", "Canettes": "can/cup", "Boîtes": "box"}[cat]
        items.append({"label": label, "category": cat, "count": c, "confidence": round(avg, 4)})

    total = sum(i["count"] for i in items)
    all_confs = [s for lst in confs.values() for s in lst]
    avg_conf = sum(all_confs) / len(all_confs) if all_confs else 0.0
    return {"items": items, "total_items": total, "avg_confidence": round(avg_conf, 4), "raw_counts": dict(raw_counts)}
