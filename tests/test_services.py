from fastapi.testclient import TestClient

from services.inventory.app.main import app as inventory_app
from services.product.app.main import app as product_app


def test_product_catalog_has_seed_data():
    response = TestClient(product_app).get("/products")
    assert response.status_code == 200
    assert any(item["sku"] == "SKU-100" for item in response.json())

def test_inventory_rejects_unknown_sku():
    response = TestClient(inventory_app).get("/inventory/UNKNOWN")
    assert response.status_code == 404
