from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_add_expense():
    response = client.post("/expenses", json={
        "title": "Coffee",
        "amount": 4.5,
        "category": "Food"
    })
    assert response.status_code == 200
    assert response.json()["expense"]["title"] == "Coffee"

def test_get_expenses():
    response = client.get("/expenses")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
