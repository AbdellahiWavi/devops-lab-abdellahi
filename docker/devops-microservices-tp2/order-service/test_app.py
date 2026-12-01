from fastapi.testclient import TestClient
from app import app
from unittest.mock import Mock, patch

client = TestClient(app)    
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_docs():
    r = client.get("/docs")
    assert r.status_code == 200
    assert "Swagger UI" in r.text

def test_orders():
    r = client.get("/orders")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@patch("httpx.AsyncClient.get")
def test_create_order(mock_get):

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 1,
        "name": "Laptop",
        "price": 9.99
    }
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    response = client.post(
        "/orders",
        json={
            "product_id": 1,
            "quantity": 2
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == 1
    assert data["product_name"] == "Laptop"
    assert data["quantity"] == 2
    assert data["total"] == 19.98
