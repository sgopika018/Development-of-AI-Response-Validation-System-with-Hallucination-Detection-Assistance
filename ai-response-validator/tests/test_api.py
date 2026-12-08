import pytest
pytest.importorskip("fastapi"); pytest.importorskip("httpx")
from fastapi.testclient import TestClient
import api
from tests.test_pipeline import FakeRetriever, FakeNLI
from validator.pipeline import validate as real_validate


def test_validate_endpoint(monkeypatch, tmp_path):
    from validator import config
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "h.db"))
    api._verifier = FakeNLI()
    monkeypatch.setattr(api, "validate", lambda q, a, verifier=None: real_validate(q, a, FakeRetriever(), verifier))
    c = TestClient(api.app)
    r = c.post("/api/validate", json={"question": "q", "answer": "Python was created by James Gosling."})
    assert r.status_code == 200 and r.json()["claims"][0]["status"] == "Contradicted"
    assert c.post("/api/validate", json={"answer": "  "}).status_code == 400
