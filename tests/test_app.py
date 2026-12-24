import os
import sys

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../app")
    )
)

from app import app


def test_health():
    app.testing = True

    with app.test_client() as client:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json["status"] == "healthy"


def test_facilities():
    app.testing = True

    with app.test_client() as client:
        response = client.get("/api/facilities")

        assert response.status_code == 200
        assert len(response.json) == 3
        assert response.json[0]["generation"] == 480


def test_total_generation():
    app.testing = True

    with app.test_client() as client:
        response = client.get("/api/summary")

        assert response.status_code == 200
        assert response.json["total_generation"] == 690
        assert response.json["offline_facilities"] == 1


def test_failure_detection(monkeypatch):
    app.testing = True
    monkeypatch.setenv("SIMULATE_FAILURE", "true")

    with app.test_client() as client:
        response = client.get("/health")

        assert response.status_code == 503
        assert response.json["status"] == "unhealthy"
