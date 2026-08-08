from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)

class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    contact = Column(String)
    address = Column(Text)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    sku = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    brand = Column(String)
    category = Column(String)
    description = Column(Text)
    image_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Batch(Base):
    __tablename__ = "batches"
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    batch_no = Column(String)
    quantity = Column(Integer, default=0)
    purchase_price = Column(Float)
    mrp = Column(Float)
    expiry_date = Column(Date)
    product = relationship("Product", backref="batches")

class Purchase(Base):
    __tablename__ = "purchases"
    id = Column(Integer, primary_key=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    date = Column(DateTime, default=datetime.utcnow)
    total = Column(Float)
    supplier = relationship("Supplier")

class PurchaseItem(Base):
    __tablename__ = "purchase_items"
    id = Column(Integer, primary_key=True)
    purchase_id = Column(Integer, ForeignKey("purchases.id"))
    batch_id = Column(Integer, ForeignKey("batches.id"))
    qty = Column(Integer)
    price = Column(Float)
    purchase = relationship("Purchase", backref="items")
    batch = relationship("Batch")

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String)
    date = Column(DateTime, default=datetime.utcnow)
    total = Column(Float)

class SaleItem(Base):
    __tablename__ = "sale_items"
    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey("sales.id"))
    batch_id = Column(Integer, ForeignKey("batches.id"))
    qty = Column(Integer)
    price = Column(Float)
    sale = relationship("Sale", backref="items")
    batch = relationship("Batch")
