"""spec.md mục 1 — F5 trình duyệt; mỗi dòng bảng ví dụ là một test."""
from conftest import chuyen, tao_vb


def test_1_nop_du_thao(client):
    id_ = tao_vb(client)
    r = chuyen(client, id_, "CB01", "nop")
    assert r.status_code == 200 and r.json()["trang_thai"] == "cho_kiem_soat"


def test_2_duyet_du_hai_cap(client):
    id_ = tao_vb(client)
    chuyen(client, id_, "CB01", "nop")
    assert chuyen(client, id_, "KS01", "duyet").json()["trang_thai"] == "cho_lanh_dao"
    assert chuyen(client, id_, "LD01", "chap_thuan").json()["trang_thai"] == "da_chap_thuan"


def test_3_nguoi_soan_khong_duyet(client):
    id_ = tao_vb(client)
    chuyen(client, id_, "CB01", "nop")
    r = chuyen(client, id_, "CB01", "duyet")
    assert r.status_code == 403 and r.json()["detail"] == "SAI_VAI_TRO"


def test_4_lanh_dao_khong_tu_duyet(client):
    id_ = tao_vb(client, "LD01")
    chuyen(client, id_, "LD01", "nop")
    chuyen(client, id_, "KS01", "duyet")
    r = chuyen(client, id_, "LD01", "chap_thuan")
    assert r.status_code == 403 and r.json()["detail"] == "TU_DUYET"


def test_5_hai_loi_cung_dung(client):
    id_ = tao_vb(client)                                    # đang du_thao
    r = chuyen(client, id_, "CB01", "chap_thuan")           # sai vai trò VÀ sai trạng thái
    assert r.status_code == 403 and r.json()["detail"] == "SAI_VAI_TRO"
    r = chuyen(client, id_, "KS01", "duyet")
    assert r.status_code == 409 and r.json()["detail"] == "SAI_TRANG_THAI"


def test_6_khong_co_van_ban(client):
    r = chuyen(client, 999, "CB01", "chap_thuan")
    assert r.status_code == 404 and r.json()["detail"] == "KHONG_CO_VAN_BAN"


def test_7_khong_co_phat_hanh(client):
    from conftest import da_chap_thuan
    id_ = da_chap_thuan(client)
    assert chuyen(client, id_, "LD01", "phat_hanh").status_code == 422


def test_tra_lai_ve_du_thao_va_ghi_nhat_ky(client, k):
    id_ = tao_vb(client)
    chuyen(client, id_, "CB01", "nop")
    assert chuyen(client, id_, "KS01", "tra_lai").json()["trang_thai"] == "du_thao"
    hd = [r[0] for r in k.execute("SELECT hanh_dong FROM nhat_ky WHERE doi_tuong = ? ORDER BY id", (str(id_),))]
    assert hd[-3:] == ["tao_du_thao", "nop", "tra_lai"]
