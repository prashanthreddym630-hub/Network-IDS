"""API tests. They use the real trained models and test set from Phase 1."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.db.session import Base, engine
from app.main import app
from app.services.alerting import alert_for
from app.services.inference import CLASSES
from features import PROCESSED_DIR


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)  # every test starts empty
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="module")
def test_set():
    return pd.read_parquet(PROCESSED_DIR / "test.parquet")


def flows_of(test_set, class_name, n=1):
    rows = test_set[test_set.target == CLASSES.index(class_name)].head(n)
    return [{"features": f} for f in rows.drop(columns="target").to_dict("records")]


@pytest.mark.parametrize("label, anomaly, expected", [
    ("Benign", False, None),
    ("Benign", True, ("low", "Anomaly")),
    ("Botnet", False, ("high", "Botnet")),
    ("PortScan", True, ("high", "PortScan")),
])
def test_alert_rules(label, anomaly, expected):
    assert alert_for({"label": label, "is_anomaly": anomaly}) == expected


def test_attack_creates_an_explained_alert(client, test_set):
    response = client.post("/predict", json={"flows": flows_of(test_set, "DoS/DDoS")})

    assert response.status_code == 200
    [result] = response.json()
    assert result["label"] == "DoS/DDoS"
    alert = client.get(f"/alerts/{result['alert_id']}").json()
    assert alert["severity"] == "high"
    assert len(alert["explanation"]) == 5


def test_stats_and_filters(client, test_set):
    flows = flows_of(test_set, "Benign", 3) + flows_of(test_set, "Botnet", 2)
    client.post("/predict", json={"flows": flows})

    stats = client.get("/stats").json()
    assert stats["total_flows"] == 5
    assert stats["flows_by_label"] == {"Benign": 3, "Botnet": 2}
    assert len(client.get("/alerts", params={"label": "Botnet"}).json()) == 2
    assert len(client.get("/alerts", params={"limit": 1}).json()) == 1


def test_anomaly_explanation(client, test_set):
    detector = client.app.state.detector
    rows = test_set[test_set.target == CLASSES.index("PortScan")].head(50)
    table = detector.to_table(rows.drop(columns="target").to_dict("records"))
    flagged = [i for i, r in enumerate(detector.predict(table)) if r["is_anomaly"]]

    explanation = detector.explain_anomaly(table.iloc[[flagged[0]]])

    assert len(explanation) == 5
    assert sum(c["contribution"] for c in explanation) > 0  # pushed towards "unusual"


def test_websocket_receives_new_alerts(client, test_set):
    with client.websocket_connect("/ws/alerts") as socket:
        client.post("/predict", json={"flows": flows_of(test_set, "Botnet")})
        assert socket.receive_json()["label"] == "Botnet"


def test_websocket_rejects_other_websites(client):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/alerts", headers={"origin": "https://example.com"}):
            pass


def test_bad_input_is_rejected(client, test_set):
    [flow] = flows_of(test_set, "Benign")
    del flow["features"]["Flow Duration"]
    response = client.post("/predict", json={"flows": [flow]})
    assert response.status_code == 422
    assert "Flow Duration" in response.json()["detail"]
    assert client.post("/predict", json={"flows": []}).status_code == 422
    assert client.get("/stats").json()["total_flows"] == 0


def test_unknown_alert(client):
    assert client.get("/alerts/999").status_code == 404
