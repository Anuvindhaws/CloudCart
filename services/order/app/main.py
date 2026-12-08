import os
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="CloudCart Order Service", version="1.0.0")
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://localhost:8002")
NOTIFICATION_URL = os.getenv("NOTIFICATION_URL", "http://localhost:8004")
ORDERS = []

class CreateOrder(BaseModel):
    customer_id: str = Field(min_length=1)
    product_sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)

@app.get("/health")
def health():
    return {"status": "UP", "service": "order-service"}

@app.post("/orders", status_code=201)
async def create_order(payload: CreateOrder):
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            stock_response = await client.post(
                f"{INVENTORY_URL}/inventory/reserve",
                json={"sku": payload.product_sku, "quantity": payload.quantity},
            )
        except httpx.HTTPError:
            raise HTTPException(status_code=503, detail="Inventory service unavailable")
        if stock_response.status_code == 409:
            raise HTTPException(status_code=409, detail="Insufficient stock")
        if stock_response.status_code == 404:
            raise HTTPException(status_code=404, detail="Product SKU not found")
        if stock_response.is_error:
            raise HTTPException(status_code=502, detail="Inventory reservation failed")

        order = {
            "order_id": str(uuid4()),
            "customer_id": payload.customer_id,
            "product_sku": payload.product_sku,
            "quantity": payload.quantity,
            "status": "CONFIRMED",
        }
        ORDERS.append(order)
        try:
            await client.post(
                f"{NOTIFICATION_URL}/notifications/order",
                json={
                    "order_id": order["order_id"],
                    "customer_id": order["customer_id"],
                    "message": "Your CloudCart order is confirmed",
                },
            )
        except httpx.HTTPError:
            # The order remains confirmed; production will use a durable message queue.
            pass
    return order

@app.get("/orders")
def list_orders():
    return ORDERS

@app.get("/orders/{order_id}")
def get_order(order_id: str):
    for order in ORDERS:
        if order["order_id"] == order_id:
            return order
    raise HTTPException(status_code=404, detail="Order not found")
