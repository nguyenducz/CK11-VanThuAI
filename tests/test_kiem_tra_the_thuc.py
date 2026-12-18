"""spec.md mục 3 — F1 kiểm tra thể thức DOCX."""
from io import BytesIO

from conftest import ai
from docx import Document
from docx.shared import Mm

from app.soan_thao import dung_docx

VB = {"loai": "thong_bao", "trich_yeu": "Về việc tổ chức tập huấn", "cac_y": ["Nội dung mô phỏng."],
      "noi_nhan": "Các đơn vị", "chuc_vu_ky": "Hiệu trưởng", "dia_danh": "Hà Nội", "ngay": "2026-12-05"}


def gui(client, raw, ten="vb.docx"):
    return client.post("/api/kiem-tra", headers=ai("CB01"), files={"tep": (ten, raw)})


def sua(fn):
    d = Document(BytesIO(dung_docx(VB)))
    fn(d)
    b = BytesIO(); d.save(b)
    return b.getvalue()


def test_15_du_thao_sinh_ra_dung_the_thuc(client):
    for loai in ["quyet_dinh", "thong_bao", "to_trinh", "ke_hoach"]:
        r = gui(client, dung_docx({**VB, "loai": loai})).json()
        assert r["so_loi"] == 0, r["loi"]


def test_16_le_trai_ranh_gioi(client):
    raw = sua(lambda d: setattr(d.sections[0], "left_margin", Mm(29.9)))
    loi = [x for x in gui(client, raw).json()["loi"] if x["ma"] == "LE_TRAI"]
    assert len(loi) == 1 and loi[0]["vi_tri"] == "Section 1" and loi[0]["dieu_khoan"].endswith("I.3")


def test_17_le_trai_dung_30(client):
    raw = sua(lambda d: setattr(d.sections[0], "left_margin", Mm(30)))
    assert "LE_TRAI" not in {x["ma"] for x in gui(client, raw).json()["loi"]}


def test_18_phong_ke_thua(client):
    raw = sua(lambda d: setattr(d.styles["Normal"].font, "name", "Arial"))
    loi = [x for x in gui(client, raw).json()["loi"] if x["ma"] == "PHONG_CHU"]
    assert loi and all("Arial" in x["mo_ta"] for x in loi) and loi[0]["vi_tri"].startswith(("Đoạn", "Bảng", "Section"))


def test_19_tu_choi_van_ban_mat(client):
    raw = sua(lambda d: d.paragraphs[0].insert_paragraph_before("MẬT"))
    r = gui(client, raw)
    assert r.status_code == 422 and r.json() == {"detail": "VAN_BAN_MAT"}


def test_cum_tu_bi_mat_thuong_khong_bi_chan(client):
    raw = sua(lambda d: d.add_paragraph("Cán bộ có trách nhiệm bảo vệ bí mật nhà nước; Độ mật: Không"))
    assert gui(client, raw).status_code == 200


def test_20_tep_khong_hop_le(client):
    r = gui(client, b"day khong phai docx", "x.docx")
    assert r.status_code == 422 and r.json()["detail"] == "TEP_KHONG_HOP_LE"
