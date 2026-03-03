from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_predict_returns_forecast_and_confidence_interval() -> None:
    response = client.post(
        "/predict",
        json={
            "projectId": "p-1",
            "horizon": 3,
            "causalInputs": {
                "managerialQuality": 0.2,
                "technicalComplexity": 0.9,
                "externalRisk": 0.8,
            },
            "history": [
                {"timestamp": "2025-01-01", "value": 100.0},
                {"timestamp": "2025-01-08", "value": 103.0},
                {"timestamp": "2025-01-15", "value": 104.0},
            ],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload.get("forecast"), list)
    assert isinstance(payload.get("confidenceInterval"), list)
    assert len(payload["forecast"]) == 3
    assert len(payload["confidenceInterval"]) == 3
