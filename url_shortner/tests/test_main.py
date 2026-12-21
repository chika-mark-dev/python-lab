from fastapi.testclient import TestClient
from datetime import datetime, timedelta, timezone
from app.models.links import Links
from concurrent.futures import ThreadPoolExecutor
from main import app
client = TestClient(app)
from app.core.config import BASE_URL

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"Status": "Ok"}
    
#Test with expires at
def test_create_link(client):
    response = client.post(
        "/links",
        json={
            "url": "https://www.python.org/",
            "expires_in_days": 5,
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["url"] == "https://www.python.org/"
    assert len(data["short_code"]) == 7
    assert data["count"] == 0
    assert data["expires_at"] is not None
    
def test_duplicate_url(client):
    response1 = client.post(
        "/links", 
        json={
            "url": "https://github.com/chika-mark-dev",
            "expires_in_days": 4,
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )
    response2 = client.post(
        "/links",
        json={
            "url": "https://github.com/chika-mark-dev",
            "expires_in_days": 4,
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )
    data1 = response1.json()
    data2 = response2.json()
    assert len(data1["short_code"]) == 7
    assert len(data2["short_code"]) == 7
    assert data1["url"] == data2["url"]
    assert data1["short_code"] != data2["short_code"]
    assert response1.status_code == 201
    assert response2.status_code == 201
    
def test_redirect(client):
    response1 = client.post(
        "/links",
        json={
            "url": "https://github.com/chika-mark-dev",
            "expires_in_days": 4,
            "user_id":"b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )
    data = response1.json()
    assert response1.status_code == 201
    short_code = data["short_code"]
    
    redirect_response = client.get(
        f"/{short_code}",
        follow_redirects=False
    )
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"]=="https://github.com/chika-mark-dev"
    
    stas_response = client.get(
        f"/links/{short_code}/stats",
    )
    assert stas_response.status_code == 200
    assert stas_response.json()["count"] == 1
    
def test_expired_link(client, db_session):
    expired_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=1)
    expired_link = Links(
        url="https://www.python.org/",
        short_code="expired1",
        count=0,
        expires_at=expired_time,
        user_id="b10e48fb-135c-4ecb-bf38-2abbab846ad3"
    )

    db_session.add(expired_link)
    db_session.commit()
    response = client.get("/expired1", follow_redirects=False)
    assert response.status_code == 410
    
    stats_response = client.get("/links/expired1/stats")
    assert stats_response.status_code == 200
    assert stats_response.json()["count"] == 0
    
def test_unknown_code_redirect(client):
    response = client.get("/nope123", follow_redirects=False)

    assert response.status_code == 404
    
def test_unknown_code_stats(client):
    response = client.get("/links/nope123/stats")

    assert response.status_code == 404

def test_invalid_url(client):
    invalid_urls =[
        "ftp://x.com",
        "javascript:alert(1)",
        "https://" + "a" * 3000
    ]
    for url in invalid_urls:
        response = client.post(
            "/links",
            json={
                "url":url
            }
        )
        assert response.status_code == 422

def test_invalid_expiry(client):
    invalid_values = [0, -1, 10_000_000]
    
    for days in invalid_values:
        response = client.post(
            "/links",
            json={
                "url": "https://www.python.org/",
                "expires_in_days": days,
                "user_id":"b10e48fb-135c-4ecb-bf38-2abbab846ad3"
            }
        )
        assert response.status_code == 422
        
def test_collision_retry_gives_up(client, monkeypatch):
    def fake_generator():
        return "AAAAAAA"
    monkeypatch.setattr("app.services.link_services.generate_short_code", fake_generator)
    first_response = client.post(
        "/links",
        json={"url": "https://www.python.org/", "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"}
    )
    assert first_response.status_code == 201    
    second_response = client.post(
        "/links",
        json={"url": "https://www.google.com/", "user_id":"b10e48fb-135c-4ecb-bf38-2abbab846ad3"}
    )
    assert second_response.status_code == 503

def test_collision_retry_recovers(client, monkeypatch):
    codes = iter(["AAAAAAA", "AAAAAAA", "BBBBBBB"])
    def fake_generator():
        return next(codes)
    monkeypatch.setattr("app.services.link_services.generate_short_code", fake_generator)
    first_response = client.post(
        "/links",
        json={"url": "https://www.python.org/", "user_id":"b10e48fb-135c-4ecb-bf38-2abbab846ad3"}
    )
    assert first_response.status_code == 201
    assert first_response.json()["short_code"] == "AAAAAAA"
    
    second_response = client.post(
        "/links",
        json={"url": "https://www.google.com/", "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"}
    )
    assert second_response.status_code == 201
    assert second_response.json()["short_code"] == "BBBBBBB"
    
def test_100_concurrent_clicks(concurrency_client):
    create_response = concurrency_client.post(
        "/links",
        json={"url": "https://www.python.org/", "user_id":"b10e48fb-135c-4ecb-bf38-2abbab846ad3"}
    )
    assert create_response.status_code == 201
    short_code = create_response.json()["short_code"]
    with ThreadPoolExecutor(max_workers=10) as executor:
        responses = list(
            executor.map(
                lambda _: concurrency_client.get(
                    f"/{short_code}",
                    follow_redirects=False
                ),
                range(100)
            )
        )
    assert len(responses) == 100
    for response in responses:
        assert response.status_code == 302
    
    stats_response = concurrency_client.get(
        f"/links/{short_code}/stats"
    )
    assert stats_response.status_code == 200
    assert stats_response.json()["count"] == 100
    
def test_expiry_days_boundary(client):
    valid_response = client.post(
        "/links",
        json={
            "url": "https://www.python.org/",
            "expires_in_days": 3650,
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )

    assert valid_response.status_code == 201

    invalid_response = client.post(
        "/links",
        json={
            "url": "https://www.google.com/",
            "expires_in_days": 3651,
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )

    assert invalid_response.status_code == 422
    
def test_for_short_url(client):
    response = client.post(
        "/links",
        json={
            "url":"https://www.python.org/",
            "user_id": "b10e48fb-135c-4ecb-bf38-2abbab846ad3"
        }
    )
    assert response.json()["short_url"] is not None
    data = response.json()
    data["short_url"] == f"{BASE_URL}/{data["short_code"]}"
    
def test_redirect_nonexistent_short_code(client):
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Short URL not found"