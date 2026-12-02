import os, json, pathlib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

app = FastAPI(title="Order Service", version="1.0.0")

PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8001")
ORDERS_FILE = pathlib.Path(os.getenv("ORDERS_FILE", "orders.json"))

orders = []


class OrderRequest(BaseModel):
    product_id: int
    quantity: int


@app.get("/health")
def health():
    return {"status": "ok", "service": "order-service"}


@app.get("/orders")
def list_orders():
    return orders


@app.post("/orders")
async def create_order(order: OrderRequest):
    async with httpx.AsyncClient(timeout=3.0) as client:
        response = await client.get(f"{PRODUCT_SERVICE_URL}/products/{order.product_id}")

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")
    response.raise_for_status()

    product = response.json()
    new_order = {
        "id": len(orders) + 1,
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": order.quantity,
        "total": round(product["price"] * order.quantity, 2),
    }
    orders.append(new_order)
    save_orders(orders)
    load_orders()  # Reload orders from file to ensure persistence
    return new_order

def load_orders(): 
    if ORDERS_FILE.exists(): 
        return json.loads(ORDERS_FILE.read_text()) 
    return [] 
 
def save_orders(orders): 
    ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True) 
    ORDERS_FILE.write_text(json.dumps(orders, indent=2)) 