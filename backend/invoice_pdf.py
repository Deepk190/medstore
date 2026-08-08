from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from fastapi.responses import StreamingResponse
import io
import os
from datetime import datetime

BUSINESS_NAME = 'Maa Durga Medical Store'
BUSINESS_GST = '1298848484'
BUSINESS_ADDR = 'Naini'
TAX_PERCENT = 12


def generate_invoice_pdf(sale, sale_items, db, engine):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 50, BUSINESS_NAME)
    c.setFont("Helvetica", 10)
    c.drawString(40, height - 65, f"GSTIN: {BUSINESS_GST}")
    c.drawString(40, height - 80, BUSINESS_ADDR)
    c.drawString(40, height - 95, f"Invoice #: {sale.id}")
    c.drawString(300, height - 95, f"Date: {sale.date.strftime('%Y-%m-%d %H:%M')}")

    # Table header
    y = height - 140
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, y, "Item")
    c.drawString(260, y, "Qty")
    c.drawString(320, y, "Rate")
    c.drawString(400, y, "Amount")
    c.setFont("Helvetica", 10)
    y -= 20

    subtotal = 0.0
    for it in sale_items:
        product = db.query(engine.table_names())
        # sale_items already contain name/price/qty
        name = it.get('product_name', 'Item')
        qty = it.get('qty', 0)
        price = it.get('price', 0.0)
        amt = qty * price
        c.drawString(40, y, name[:30])
        c.drawString(260, y, str(qty))
        c.drawString(320, y, f"{price:.2f}")
        c.drawString(400, y, f"{amt:.2f}")
        y -= 18
        subtotal += amt

    tax = subtotal * (TAX_PERCENT / 100.0)
    total = subtotal + tax

    y -= 10
    c.drawString(320, y, "Subtotal:")
    c.drawString(400, y, f"{subtotal:.2f}")
    y -= 18
    c.drawString(320, y, f"Tax ({TAX_PERCENT}%):")
    c.drawString(400, y, f"{tax:.2f}")
    y -= 18
    c.setFont("Helvetica-Bold", 12)
    c.drawString(320, y, "Total:")
    c.drawString(400, y, f"{total:.2f}")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
