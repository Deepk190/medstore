from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models import Base, Product, Batch, Supplier, Purchase, PurchaseItem, Sale, SaleItem
from datetime import date, datetime
from dotenv import load_dotenv
import os, shutil, io
from backend.invoice_pdf import generate_invoice_pdf
from fastapi.responses import StreamingResponse

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set in environment. Copy backend/.env.example to backend/.env and edit it.")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# create tables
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
    from datetime import timedelta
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

# Purchases
class PurchaseItemIn(BaseModel):
    product_id: int
    batch_no: str | None = None
    qty: int
    price: float | None = None
    expiry_date: date | None = None

class PurchaseCreate(BaseModel):
    supplier_id: int | None = None
    items: list[PurchaseItemIn]

@app.post("/purchases")
def create_purchase(p: PurchaseCreate):
    db = SessionLocal()
    purchase = Purchase(supplier_id=p.supplier_id, date=datetime.utcnow(), total=0.0)
    db.add(purchase); db.commit(); db.refresh(purchase)
    total = 0.0
    for it in p.items:
        # create batch for each item
        batch = Batch(product_id=it.product_id, batch_no=it.batch_no, quantity=it.qty, purchase_price=it.price, mrp=it.price, expiry_date=it.expiry_date)
        db.add(batch); db.commit(); db.refresh(batch)
        pi = PurchaseItem(purchase_id=purchase.id, batch_id=batch.id, qty=it.qty, price=it.price)
        db.add(pi); db.commit()
        total += (it.price or 0.0) * it.qty
    purchase.total = total
    db.add(purchase); db.commit(); db.refresh(purchase)
    db.close()
    return {"id": purchase.id, "total": purchase.total}

@app.get("/purchases")
def list_purchases():
    db = SessionLocal()
    purchases = db.query(Purchase).all()
    out = []
    for pur in purchases:
        out.append({"id": pur.id, "supplier_id": pur.supplier_id, "total": pur.total, "date": pur.date})
    db.close()
    return out

# Sales
class SaleItemIn(BaseModel):
    product_id: int
    qty: int
    price: float | None = None

class SaleCreate(BaseModel):
    customer_name: str | None = None
    items: list[SaleItemIn]

@app.post("/sales")
def create_sale(s: SaleCreate):
    db = SessionLocal()
    sale = Sale(customer_name=s.customer_name, date=datetime.utcnow(), total=0.0)
    db.add(sale); db.commit(); db.refresh(sale)
    subtotal = 0.0

    for it in s.items:
        need = it.qty
        # FIFO: order batches by expiry_date (nulls last) then id
        batches = db.query(Batch).filter(Batch.product_id == it.product_id, Batch.quantity > 0).order_by(Batch.expiry_date.asc().nulls_last(), Batch.id.asc()).all()
        for b in batches:
            if need <= 0:
                break
            take = min(b.quantity, need)
            # decrement batch
            b.quantity -= take
            db.add(b); db.commit()
            si = SaleItem(sale_id=sale.id, batch_id=b.id, qty=take, price=it.price or 0.0)
            db.add(si); db.commit()
            subtotal += (it.price or 0.0) * take
            need -= take
        if need > 0:
            db.rollback()
            db.close()
            raise HTTPException(400, f"Insufficient stock for product {it.product_id}")

    tax = subtotal * (12.0 / 100.0)
    total = subtotal + tax
    sale.total = total
    db.add(sale); db.commit(); db.refresh(sale)

    # build sale items detail for invoice
    sale_items = []
    items = db.query(SaleItem).filter(SaleItem.sale_id == sale.id).all()
    for i in items:
        prod = db.query(Product).get(db.query(Batch).get(i.batch_id).product_id)
        sale_items.append({"product_name": prod.name if prod else 'Item', "qty": i.qty, "price": i.price})

    db.close()
    return {"id": sale.id, "total": sale.total}

@app.get("/sales")
def list_sales():
    db = SessionLocal()
    sales = db.query(Sale).all()
    out = [{"id": x.id, "customer_name": x.customer_name, "total": x.total, "date": x.date} for x in sales]
    db.close()
    return out

@app.get("/invoices/{sale_id}/pdf")
def invoice_pdf(sale_id: int):
    db = SessionLocal()
    sale = db.query(Sale).get(sale_id)
    if not sale:
        db.close()
        raise HTTPException(404, "Sale not found")
    items = db.query(SaleItem).filter(SaleItem.sale_id == sale.id).all()
    sale_items = []
    for it in items:
        batch = db.query(Batch).get(it.batch_id)
        prod = db.query(Product).get(batch.product_id) if batch else None
        sale_items.append({"product_name": prod.name if prod else 'Item', "qty": it.qty, "price": it.price})

    pdfbuf = generate_invoice_pdf(sale, sale_items, db, db)
    db.close()
    return StreamingResponse(pdfbuf, media_type='application/pdf', headers={"Content-Disposition": f"attachment; filename=invoice_{sale_id}.pdf"})
