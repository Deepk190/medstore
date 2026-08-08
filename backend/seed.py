from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models import Base, Supplier, Product, Batch, Purchase, PurchaseItem, Sale, SaleItem
from dotenv import load_dotenv
import os
import base64

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

# small 1x1 png base64 (red dot)
IMG1 = b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='
IMG2 = b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8z8AABQUBAOu5q6AAAAAASUVORK5CYII='


def write_image(path, data_b64):
    with open(path, 'wb') as f:
        f.write(base64.b64decode(data_b64))


def seed():
    os.makedirs(os.path.join(os.path.dirname(__file__), 'media'), exist_ok=True)
    img1 = os.path.join(os.path.dirname(__file__), 'media', 'sample1.png')
    img2 = os.path.join(os.path.dirname(__file__), 'media', 'sample2.png')
    write_image(img1, IMG1)
    write_image(img2, IMG2)

    Base.metadata.create_all(bind=engine)
    db = Session()

    # Suppliers
    sup = Supplier(name='Default Supplier', contact='9999999999', address='Local')
    db.add(sup); db.commit(); db.refresh(sup)

    # Products
    p1 = Product(sku='PARA500', name='Paracetamol 500mg', brand='Acme', image_path=img1)
    p2 = Product(sku='AMOX250', name='Amoxicillin 250mg', brand='BestPharma', image_path=img2)
    db.add_all([p1, p2]); db.commit()

    # Batches
    b1 = Batch(product_id=p1.id, batch_no='B-PARA-001', quantity=100, purchase_price=50.0, mrp=60.0, expiry_date=None)
    b2 = Batch(product_id=p2.id, batch_no='B-AMOX-001', quantity=50, purchase_price=100.0, mrp=120.0, expiry_date=None)
    db.add_all([b1, b2]); db.commit()

    print('Seed completed')

if __name__ == '__main__':
    seed()
