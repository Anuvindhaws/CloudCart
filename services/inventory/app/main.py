from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="CloudCart Inventory Service", version="1.0.0")
STOCK = {"SKU-100": 25, "SKU-200": 12, "SKU-300": 40}

class Reservation(BaseModel):
    sku: str
    quantity: int = Field(gt=0)

@app.get("/health")
def health():
    return {"status": "UP", "service": "inventory-service"}

@app.get("/inventory/{sku}")
def get_stock(sku: str):
    if sku not in STOCK:
        raise HTTPException(status_code=404, detail="SKU not found")
    return {"sku": sku, "available": STOCK[sku]}

@app.post("/inventory/reserve")
def reserve(payload: Reservation):
    if payload.sku not in STOCK:
        raise HTTPException(status_code=404, detail="SKU not found")
    if STOCK[payload.sku] < payload.quantity:
        raise HTTPException(status_code=409, detail="Insufficient stock")
    STOCK[payload.sku] -= payload.quantity
    return {"sku": payload.sku, "reserved": payload.quantity, "remaining": STOCK[payload.sku]}
