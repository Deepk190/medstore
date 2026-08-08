import os
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models import Base, Product, Batch, Supplier, Purchase, PurchaseItem, Sale, SaleItem, User
from datetime import date
from dotenv import load_dotenv
import shutil
from passlib.hash import bcrypt

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set in environment. Copy backend/.env.example to backend/.env and edit it.")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MedStore API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MEDIA_DIR = os.path.join(os.path.dirname(__file__), "media")
os.makedirs(MEDIA_DIR, exist_ok=True)

class ProductCreate(BaseModel):
    sku: str
    name: str
    brand: str | None = None
    category: str | None = None
    description: str | None = None

@app.post("/products")
def create_product(p: ProductCreate):
    db = SessionLocal()
    if db.query(Product).filter_by(sku=p.sku).first():
        db.close()
        raise HTTPException(400, "SKU exists")
    prod = Product(sku=p.sku, name=p.name, brand=p.brand, category=p.category, description=p.description)
    db.add(prod)
    db.commit(); db.refresh(prod); db.close()
    return {"id": prod.id, "sku": prod.sku, "name": prod.name}

@app.get("/products")
def list_products():
    db = SessionLocal()
    prods = db.query(Product).all()
    result = []
    for x in prods:
        result.append({"id": x.id, "sku": x.sku, "name": x.name, "brand": x.brand, "image_path": x.image_path})
    db.close()
    return result

@app.post("/products/{product_id}/image")
def upload_image(product_id: int, file: UploadFile = File(...)):
    db = SessionLocal()
    prod = db.query(Product).get(product_id)
    if not prod:
        db.close()
        raise HTTPException(404, "Product not found")
    filename = f"{product_id}_{file.filename}"
    dest = os.path.join(MEDIA_DIR, filename)
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    prod.image_path = dest
    db.add(prod); db.commit(); db.refresh(prod); db.close()
    return {"image_path": prod.image_path}

class BatchCreate(BaseModel):
    product_id: int
    batch_no: str | None = None
    quantity: int
    purchase_price: float | None = None
    mrp: float | None = None
    expiry_date: date | None = None

@app.post("/batches")
def create_batch(b: BatchCreate):
    db = SessionLocal()
    batch = Batch(product_id=b.product_id, batch_no=b.batch_no, quantity=b.quantity,
                  purchase_price=b.purchase_price, mrp=b.mrp, expiry_date=b.expiry_date)
    db.add(batch); db.commit(); db.refresh(batch); db.close()
    return {"id": batch.id, "product_id": batch.product_id}

@app.get("/batches")
def list_batches():
    db = SessionLocal()
    batches = db.query(Batch).all()
    out = []
    for b in batches:
        out.append({"id": b.id, "product_id": b.product_id, "batch_no": b.batch_no, "quantity": b.quantity, "expiry_date": b.expiry_date})
    db.close()
    return out

@app.get("/expiry-alerts")
def expiry_alerts(days: int = 30):
    db = SessionLocal()
    from datetime import datetime, timedelta
    cutoff = datetime.utcnow().date() + timedelta(days=days)
    results = db.query(Batch).filter(Batch.expiry_date != None, Batch.expiry_date <= cutoff).all()
    out = []
    for b in results:
        out.append({"id": b.id, "product_id": b.product_id, "batch_no": b.batch_no, "expiry_date": b.expiry_date, "quantity": b.quantity})
    db.close()
    return out

# Supplier endpoints
class SupplierCreate(BaseModel):
    name: str
    contact: str | None = None
    address: str | None = None

@app.post("/suppliers")
def create_supplier(s: SupplierCreate):
    db = SessionLocal()
    sup = Supplier(name=s.name, contact=s.contact, address=s.address)
    db.add(sup); db.commit(); db.refresh(sup); db.close()
    return {"id": sup.id, "name": sup.name}

@app.get("/suppliers")
def list_suppliers():
    db = SessionLocal()
    sups = db.query(Supplier).all()
    out = [{"id": x.id, "name": x.name, "contact": x.contact} for x in sups]
    db.close()
    return out

# NOTE: Purchases and sales endpoints are left simple for you to extend.
