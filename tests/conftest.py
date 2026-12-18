"""Mỗi lần chạy test dùng CSDL tạm và chế độ offline — không đụng dữ liệu thật, không cần Ollama."""
import os
import sys
import tempfile
from pathlib import Path

_t = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(_t, "test.db"), OUT_DIR=_t, LLM_MODE="offline",
                  THOI_DIEM="2026-12-18T09:00:00")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import db as csdl  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def k():
    c = csdl.ket_noi()
    csdl.nap_nguoi_dung(c)
    for bang in ["so_van_ban", "bo_dem", "hanh_dong_cho", "nhac_viec", "van_ban"]:
        c.execute(f"DELETE FROM {bang}")
    yield c
    c.close()


@pytest.fixture()
def client(k):
    with TestClient(app) as c:
        yield c


def ai(ma):
    return {"X-Nguoi-Dung": ma}


def tao_vb(client, nguoi="CB01", loai="quyet_dinh"):
    r = client.post("/api/du-thao", headers=ai(nguoi), json={
        "loai": loai, "trich_yeu": "Về việc tổ chức tập huấn nghiệp vụ văn thư", "ngay": "2026-12-18",
        "cac_y": ["Tổ chức tập huấn cho cán bộ văn thư các đơn vị.", "Văn phòng chủ trì thực hiện."]})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def chuyen(client, id_, nguoi, hanh_dong):
    return client.post(f"/api/du-thao/{id_}/chuyen", headers=ai(nguoi), json={"hanh_dong": hanh_dong})


def da_chap_thuan(client, nguoi="CB01"):
    id_ = tao_vb(client, nguoi)
    assert chuyen(client, id_, nguoi, "nop").status_code == 200
    assert chuyen(client, id_, "KS01", "duyet").status_code == 200
    assert chuyen(client, id_, "LD01", "chap_thuan").status_code == 200
    return id_
