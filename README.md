# CloudCart – Microservices Starter

A sandbox-first e-commerce microservices project.

## Services
- product-service: product catalogue (`8001`)
- inventory-service: stock lookup and reservation (`8002`)
- order-service: creates orders and reserves inventory (`8003`)
- notification-service: accepts order notification events (`8004`)

## Run locally (Windows PowerShell)
```powershell
cd cloudcart
docker compose up --build
```

Check:
- http://localhost:8001/health
- http://localhost:8002/health
- http://localhost:8003/health
- http://localhost:8004/health

Swagger UI:
- http://localhost:8001/docs (and corresponding ports)

## Try the workflow
```powershell
Invoke-RestMethod http://localhost:8001/products
Invoke-RestMethod http://localhost:8002/inventory/SKU-100
$body = @{ customer_id = "CUST-001"; product_sku = "SKU-100"; quantity = 2 } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8003/orders -Method Post -ContentType "application/json" -Body $body
Invoke-RestMethod http://localhost:8002/inventory/SKU-100
```

## Run tests
```powershell
python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "."
pytest
```

## Important sandbox limitations
This first milestone uses in-memory demo data so it is easy to run on a modest laptop. Data resets when containers restart. It is not production-ready yet. In subsequent milestones we will add PostgreSQL persistence (one database/schema per service), RabbitMQ event-driven notifications, authentication, secrets, observability, and Kubernetes deployment configuration.

## Delivery environments
We will promote the same versioned image through `testing`, `staging`, and `production`. Environment configuration and secrets will differ; application code should not.
