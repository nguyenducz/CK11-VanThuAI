"""spec.md mục 2 — F4 sổ văn bản, cấp số tự động và đồng thời."""
import threading

from conftest import ai, chuyen, da_chap_thuan, tao_vb

from app import config, db as csdl, so_van_ban
from app.db import LoiNghiepVu


def cap(client, id_):
    return client.post("/api/so/di", headers=ai("VT01"), json={"van_ban_id": id_})


def den(client, so_goc, co_quan="Sở Giáo dục (mô phỏng)"):
    return client.post("/api/so/den", headers=ai("VT01"), json={
        "co_quan_gui": co_quan, "so_ky_hieu_goc": so_goc, "ngay_den": "2026-12-18", "trich_yeu": "Về việc báo cáo"})


def test_8_so_dau_tien_la_1(client):
    r = cap(client, da_chap_thuan(client))
    assert r.status_code == 201 and r.json()["so"] == 1 and r.json()["ky_hieu"] == "01/QĐ-ĐHMP"


def test_9_lien_tiep_va_dem_rieng_chieu(client):
    for _ in range(2):
        cap(client, da_chap_thuan(client))
    assert cap(client, da_chap_thuan(client)).json()["so"] == 3
    assert den(client, "12/SGD-VP").json()["so"] == 1


def test_10_sang_nam_moi_dem_lai(client, monkeypatch):
    cap(client, da_chap_thuan(client))
    id_ = da_chap_thuan(client)
    monkeypatch.setattr(config, "THOI_DIEM", "2027-01-01T08:00:00")
    r = cap(client, id_).json()
    assert r["nam"] == 2027 and r["so"] == 1


def test_11_chua_chap_thuan(client):
    id_ = tao_vb(client)
    chuyen(client, id_, "CB01", "nop")
    chuyen(client, id_, "KS01", "duyet")
    r = cap(client, id_)
    assert r.status_code == 409 and r.json()["detail"] == "CHUA_CHAP_THUAN"


def test_12_khong_cap_hai_lan(client):
    id_ = da_chap_thuan(client)
    cap(client, id_)
    r = cap(client, id_)
    assert r.status_code == 409 and r.json()["detail"] == "DA_CAP_SO"


def test_13_van_ban_den_trung(client):
    den(client, "12/SGD-VP")
    r = den(client, "12/SGD-VP")
    assert r.status_code == 409 and r.json()["detail"] == "DA_VAO_SO"


def test_chi_van_thu_ghi_so(client):
    r = client.post("/api/so/di", headers=ai("LD01"), json={"van_ban_id": da_chap_thuan(client)})
    assert r.status_code == 403 and r.json()["detail"] == "SAI_VAI_TRO"


def test_14_dong_thoi_khong_trung(client, k):
    ids = [da_chap_thuan(client) for _ in range(40)]
    loi = []

    def chay(viec):
        c = csdl.ket_noi()
        try:
            viec(c)
        except LoiNghiepVu as e:
            loi.append(e.chi_tiet)
        finally:
            c.close()

    viec = [lambda c, i=i: so_van_ban.cap_so_di(c, "VT01", i) for i in ids] + \
           [lambda c, i=i: so_van_ban.vao_so_den(c, "VT01", "Bộ (mô phỏng)", f"{i}/BMP", "2026-12-18", "Về việc") for i in range(40)]
    luong = [threading.Thread(target=chay, args=(v,)) for v in viec]
    for t in luong:
        t.start()
    for t in luong:
        t.join()
    assert loi == []
    for chieu in ("di", "den"):
        so = [r[0] for r in k.execute("SELECT so FROM so_van_ban WHERE chieu = ? ORDER BY so", (chieu,))]
        assert so == list(range(1, 41))
