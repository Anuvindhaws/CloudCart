from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="CloudCart Notification Service", version="1.0.0")
NOTIFICATIONS = []

class OrderNotification(BaseModel):
    order_id: str
    customer_id: str
    message: str

@app.get("/health")
def health():
    return {"status": "UP", "service": "notification-service"}

@app.post("/notifications/order")
def notify_order(payload: OrderNotification):
    record = payload.model_dump()
    NOTIFICATIONS.append(record)
    print(f"ORDER NOTIFICATION: {record}", flush=True)
    return {"accepted": True, "notification": record}

@app.get("/notifications")
def list_notifications():
    return NOTIFICATIONS
