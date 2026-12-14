from collections import Counter
from pathlib import Path
import cv2
from ultralytics import YOLO

source = Path("../dataset/raw")
sortie = Path("../dataset/test_results")
sortie.mkdir(parents=True, exist_ok=True)

model = YOLO("yolo26n.pt")
photos = [p for p in sorted(source.iterdir()) if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]

for chemin in photos:
    result = model(chemin, conf=0.25, verbose=False)[0]
    cv2.imwrite(str(sortie / f"{chemin.stem}_detect.jpg"), result.plot())
    counts = Counter(result.names[int(c)] for c in result.boxes.cls)
    print(chemin.name, dict(counts))