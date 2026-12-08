from fastapi import FastAPI, HTTPException

app = FastAPI(title="CloudCart Product Service", version="1.0.0")
PRODUCTS = [
    {"sku": "SKU-100", "name": "Wireless Mouse", "price": 19.99},
    {"sku": "SKU-200", "name": "Mechanical Keyboard", "price": 69.99},
    {"sku": "SKU-300", "name": "USB-C Hub", "price": 34.50},
]

@app.get("/health")
def health():
    return {"status": "UP", "service": "product-service"}

@app.get("/products")
def list_products():
    return PRODUCTS

@app.get("/products/{sku}")
def get_product(sku: str):
    for product in PRODUCTS:
        if product["sku"] == sku:
            return product
    raise HTTPException(status_code=404, detail="Product not found")
