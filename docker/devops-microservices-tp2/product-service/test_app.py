from fastapi.testclient import TestClient
from app import app

client = TestClient(app)    
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_docs():
    r = client.get("/docs")
    assert r.status_code == 200
    assert "Swagger UI" in r.text

def test_products():
    r = client.get("/products")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_product():
    r = client.get("/products/1")
    assert r.status_code == 200
    assert isinstance(r.json(), dict)

def test_product_not_found():
    r = client.get("/products/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Product not found"
