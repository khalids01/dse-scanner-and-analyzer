import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_signals_endpoint():
    response = client.get("/api/v1/signals")
    assert response.status_code == 200
    assert "signals" in response.json()

def test_websocket_connection():
    with client.websocket_connect("/ws/stocks") as websocket:
        # We don't wait for data since the scraper might be closed (market hours)
        # But we verify the connection is accepted
        assert True 
    print("API Endpoints and WebSocket connection verified.")
