# SmartShelf — Intelligent Inventory Assistant

SmartShelf est une application web intelligente de suivi des stocks qui combine **vision par ordinateur (YOLO/OpenCV)** et **analyse prédictive (Pandas / Scikit-learn)** pour aider à surveiller un inventaire à partir de photos d'étagères.

> Projet personnel — Computer Vision, Data Science & Software Engineering.

## Fonctionnalités
- **Détection produits (CV)** : upload d'une photo d'étagère, détection YOLO, comptage par catégorie (Bouteilles, Canettes, Boîtes), score de confiance, image annotée.
- **Gestion de stock** : CRUD produits, seuil minimum, stock physique enregistré, mouvements (IN/OUT/ADJUST), alerte stock faible.
- **Ventes & analyse** : saisie/import CSV, historique, agrégations et tendances (Pandas).
- **Prévision & recommandations** : moyenne mobile (baseline) comparée à une régression linéaire, MAE/RMSE, recommandation de réapprovisionnement (stock actuel vs demande prévue).
- **Dashboard Angular** : indicateurs, graphiques, historique des détections, recommandations.

## Architecture
`
frontend/ (Angular)  --HTTP/JSON-->  backend/ (FastAPI, Python)
                                         ├── YOLO + OpenCV (détection)
                                         ├── Pandas + Scikit-learn (prévision)
                                         └── SQLite (produits, ventes, détections)
`

## Structure
`
SmartShelf/
├── frontend/                 # Angular (dashboard, produits, détection, prévisions)
├── backend/                  # FastAPI (API REST + services CV/forecast)
│   └── app/{api,models,schemas,services,database}
├── computer-vision/          # dataset, scripts, inférence YOLO
├── forecasting/              # données/expériences prévision
└── docs/
`

## Lancer le projet

### 1) Backend (FastAPI)
`ash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
`
API : http://127.0.0.1:8000 (docs Swagger : http://127.0.0.1:8000/docs)

### 2) Frontend (Angular)
`ash
cd frontend
npm install
npm start
`
App : http://localhost:4200

## Détection (YOLO)
Le service mappe les classes COCO proches vers les catégories métier :
- ottle → Bouteilles, cup/can → Canettes, owl/box → Boîtes.
Le modèle par défaut est yolo26n.pt (ou YOLO_MODEL via variable d'env). Pour un usage réel, ré-entraîner YOLO sur un dataset annoté (Roboflow/Colab).

## Données de démo
Au premier lancement, le backend insère 3 produits et 30 jours de ventes simulées (seed) pour rendre le dashboard/prévision fonctionnels immédiatement. Les photos du dossier computer-vision/dataset/ servent d'exemples pour la détection.

## Limites (assumées)
- Le comptage par photo est une **estimation du stock visible**, distincte du stock physique enregistré.
- La prévision est une baseline (moyenne mobile / régression linéaire) adaptée à un petit historique.
- La détection utilise un modèle pré-entraîné COCO (mapping de classes) ; un fine-tuning sur vos produits améliorerait la précision.

## Stack
Python, FastAPI, SQLAlchemy, Pandas, Scikit-learn, OpenCV, Ultralytics YOLO, Angular, TypeScript.
