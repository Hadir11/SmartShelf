from collections import Counter
import cv2
from ultralytics import YOLO

model = YOLO("yolo26n.pt")
result = model("etagere.jpg", conf=0.25)[0]

cv2.imwrite("resultat.jpg", result.plot())

counts = Counter(result.names[int(c)] for c in result.boxes.cls)
print(counts)