"""Máy chủ sống, chế độ offline; xác thực demo trả đúng mã trạng thái."""
from fastapi.testclient import TestClient

from app.main import app


def test_may_chu_song():
    r = TestClient(app).get("/api/suc-khoe")
    assert r.status_code == 200 and r.json()["llm"] == "offline"


def test_thieu_danh_tinh_401_ma_la_403(client):
    assert client.get("/api/du-thao").status_code == 401
    assert client.get("/api/du-thao", headers={"X-Nguoi-Dung": "XX99"}).status_code == 403
