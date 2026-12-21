from fastapi.testclient import TestClient
from datetime import datetime, timedelta, timezone
from app.models.links import Links
from concurrent.futures import ThreadPoolExecutor
from main import app
client = TestClient(app)

def test_create_user(client):
    response = client.post(
        "/sign_up",
        json={
            "name": "Chika Mark",
            "password": "TestUser1234",
            "email": "chikamark89@gmail.com"
        }
    )
    assert response.status_code == 201
    