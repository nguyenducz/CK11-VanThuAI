"""spec.md mục 5 — M9 nhắc việc theo lịch, chạy lại an toàn, ngoại lệ vào hàng đợi."""
from conftest import ai, chuyen, tao_vb


def test_27_nhac_va_ngoai_le(client, k):
    a, b = tao_vb(client), tao_vb(client)
    for i in (a, b):
        chuyen(client, i, "CB01", "nop")
    k.execute("UPDATE van_ban SET cap_nhat_luc = '2026-12-17T23:00:00' WHERE id = ?", (a,))   # chờ 10 giờ
    k.execute("UPDATE van_ban SET cap_nhat_luc = '2026-12-16T07:00:00' WHERE id = ?", (b,))   # chờ 50 giờ
    r = client.post("/api/nhac-viec", headers=ai("VT01")).json()
    assert r["moi"] == {"nhac": 1, "ngoai_le": 1} and r["hang_ngoai_le"][0]["van_ban_id"] == b


def test_28_chay_lai_an_toan(client, k):
    chuyen(client, tao_vb(client), "CB01", "nop")
    client.post("/api/nhac-viec", headers=ai("VT01"))
    r = client.post("/api/nhac-viec", headers=ai("VT01")).json()
    assert r["moi"] == {"nhac": 0, "ngoai_le": 0}
    assert k.execute("SELECT COUNT(*) FROM nhac_viec").fetchone()[0] == 1


def test_chi_van_thu_chay_nhac_viec(client):
    assert client.post("/api/nhac-viec", headers=ai("CB01")).status_code == 403
