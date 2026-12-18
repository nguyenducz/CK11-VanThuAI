"""spec.md mục 4 — F3 hỏi căn cứ có trích dẫn, ngưỡng từ chối, cảnh báo hết hiệu lực."""
import json

from app import config, rag


def test_cat_theo_cau_truc():
    ids = [d["id"] for d in rag.kho()]
    assert "NĐ30 · I.3" in ids and "QC2026 · Điều 5" in ids and len(ids) == len(set(ids)) == 16


def test_21_tra_loi_co_trich_dan(client):
    r = client.post("/api/hoi", json={"cau_hoi": "Lề trái của văn bản là bao nhiêu mm?"}).json()
    assert r["trich_dan"] == ["NĐ30 · I.3"] and "30 mm" in r["tra_loi"]


def test_22_ngoai_pham_vi_tu_choi(client):
    r = client.post("/api/hoi", json={"cau_hoi": "Giá bitcoin hôm nay bao nhiêu?"}).json()
    assert r["tra_loi"] == rag.TU_CHOI and r["trich_dan"] == [] and r["lop_tu_choi"] == 1


def test_23_canh_bao_het_hieu_luc(client):
    r = client.post("/api/hoi", json={"cau_hoi": "Thời hạn duyệt 72 giờ là bao lâu?"}).json()
    assert any("QC2024" in c for c in r["canh_bao"])
    assert r["trich_dan"] == ["QC2026 · Điều 5"]


def test_recall_tai_3_toi_thieu_27_tren_30():
    vang = json.loads((config.DATA / "cau_hoi_vang.json").read_text(encoding="utf-8"))
    assert len(vang) == 30
    dung = sum(any(d["id"] == c["nguon"] for _, d in rag.tim(c["hoi"])) for c in vang)
    assert dung >= 27
