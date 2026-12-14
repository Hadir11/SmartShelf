from pathlib import Path
from PIL import Image, ImageOps

source = Path("dataset/raw")
sortie = Path("dataset/processed")
sortie.mkdir(parents=True, exist_ok=True)

photos = [p for p in sorted(source.iterdir()) if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]

for i, chemin in enumerate(photos, start=1):
    image = ImageOps.exif_transpose(Image.open(chemin)).convert("RGB")
    image.thumbnail((1600, 1600))
    image.save(sortie / f"img_{i:04d}.jpg", quality=90)

print(f"{len(photos)} images préparées")