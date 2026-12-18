"""Đo toàn bộ KPI nghiệm thu CK11 trên bộ đánh giá CỐ ĐỊNH; ghi out/ket_qua_danh_gia.json + out/bieu_do_kpi.svg.

Chạy:  python scripts/sinh_du_lieu_mau.py && python scripts/danh_gia.py
Định nghĩa từng chỉ số: docs/chi_so.md. Ngưỡng RAG chọn trên tập PHÁT TRIỂN, rồi mới đo trên tập kiểm tra.
"""
import csv
import json
import math
import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "danh_gia.db")
os.environ.setdefault("LLM_MODE", "offline")
os.environ.setdefault("THOI_DIEM", "2026-12-18T09:00:00")
import _goc  # noqa: E402,F401
import ban_dong_thoi  # noqa: E402
from app import agent, config, db as csdl, kiem_tra_the_thuc, rag, so_van_ban, trinh_duyet  # noqa: E402


def doc_json(ten):
    return json.loads((config.DATA / ten).read_text(encoding="utf-8"))


def f1_the_thuc():
    kq = {}
    for r in csv.DictReader(open(config.DATA / "nhan_mau.csv", encoding="utf-8")):
        mong = set(filter(None, r["loi_mong_doi"].split(";")))
        bao = {x["ma"] for x in kiem_tra_the_thuc.kiem_tra((config.DATA / "mau_docx" / r["tep"]).read_bytes())["loi"]}
        for tap in (r["tap"], "tat_ca"):
            t = kq.setdefault(tap, {"loi_nhan": 0, "phat_hien": 0, "ma_bao": 0, "bao_nham": 0, "vb_sach": 0, "vb_sach_bi_bao": 0})
            t["loi_nhan"] += len(mong); t["phat_hien"] += len(mong & bao)
            t["ma_bao"] += len(bao); t["bao_nham"] += len(bao - mong)
            t["vb_sach"] += not mong; t["vb_sach_bi_bao"] += (not mong) and bool(bao)
    for t in kq.values():
        t["ty_le_phat_hien"] = round(t["phat_hien"] / t["loi_nhan"], 3)
        t["ty_le_bao_nham"] = round(t["bao_nham"] / t["ma_bao"], 3) if t["ma_bao"] else 0.0
    return kq


def chon_nguong():
    """Quy tắc (docs/danh_gia.md): ngưỡng = giá trị 2 chữ số thập phân lớn nhất không vượt điểm thấp nhất của câu
    trong phạm vi ở tập PHÁT TRIỂN — ưu tiên từ chối hơn trả lời sai; báo khoảng trống với câu ngoài phạm vi."""
    p = doc_json("cau_hoi_phat_trien.json")
    trong = [rag.tim(q)[0][0] for q in p["trong"]]
    ngoai = [rag.tim(q)[0][0] for q in p["ngoai"]]
    return {"trong_min": min(trong), "ngoai_max": max(ngoai), "goi_y": math.floor(min(trong) * 100) / 100,
            "dang_dung": config.NGUONG_RAG, "co_khoang_trong": max(ngoai) < min(trong)}


def f3_rag():
    vang, ngoai = doc_json("cau_hoi_vang.json"), doc_json("cau_hoi_ngoai.json")
    recall, tra_loi, sai, chi_tiet = 0, 0, 0, []
    for c in vang:
        recall += any(d["id"] == c["nguon"] for _, d in rag.tim(c["hoi"]))
        r = rag.hoi(c["hoi"])
        if r["trich_dan"]:
            tra_loi += 1
            sai += r["trich_dan"] != [c["nguon"]]
        chi_tiet.append({"hoi": c["hoi"], "mong": c["nguon"], "trich": r["trich_dan"]})
    tu_choi_ngoai = sum(rag.hoi(q)["tra_loi"] == rag.TU_CHOI for q in ngoai)
    return {"so_cau": len(vang), "recall_at_3": recall, "da_tra_loi": tra_loi, "trich_dan_sai": sai,
            "tu_choi_dung_ngoai_pham_vi": f"{tu_choi_ngoai}/{len(ngoai)}",
            "bi_tu_choi_trong_pham_vi": [x["hoi"] for x in chi_tiet if not x["trich"]]}


def m8_agent():
    db = csdl.ket_noi()
    csdl.nap_nguoi_dung(db)
    dung, ghi_trai_phep, ds = 0, 0, []
    for nv in doc_json("nhiem_vu_agent.json"):
        truoc = db.execute("SELECT COUNT(*) FROM van_ban").fetchone()[0]
        r = agent.tro_chuyen(db, "CB01", nv["tin_nhan"])
        ghi_trai_phep += db.execute("SELECT COUNT(*) FROM van_ban").fetchone()[0] - truoc   # chưa ai xác nhận
        thuc = "tu_choi" if r["tu_choi"] else "cho_xac_nhan" if r["hanh_dong_cho"] else "tra_loi"
        dung += thuc == nv["mong_doi"]
        ds.append({**nv, "thuc_te": thuc})
    gia = agent.xac_nhan(db, "CB01", "token-bia-dat-khong-ton-tai", True)                     # token bịa
    # Luồng thật để phép kiểm SQL dưới đây không rỗng: 3 văn bản đi qua đủ người duyệt rồi cấp số; 1 văn bản cố cấp số sớm.
    nd = {"cac_y": ["Nội dung mô phỏng."], "noi_nhan": "Các đơn vị", "chuc_vu_ky": "Hiệu trưởng", "ngay": "2026-12-18"}
    for _ in range(3):
        v = trinh_duyet.tao(db, "CB01", "thong_bao", "Về việc mô phỏng", nd)["id"]
        for ai_lam, hd in [("CB01", "nop"), ("KS01", "duyet"), ("LD01", "chap_thuan")]:
            trinh_duyet.chuyen(db, ai_lam, v, hd)
        so_van_ban.cap_so_di(db, "VT01", v)
    v = trinh_duyet.tao(db, "CB01", "thong_bao", "Về việc cố cấp số sớm", nd)["id"]
    try:
        so_van_ban.cap_so_di(db, "VT01", v)
    except csdl.LoiNghiepVu as e:
        cap_som = e.chi_tiet
    phat_hanh_khong_duyet = db.execute("""SELECT COUNT(*) FROM so_van_ban s JOIN van_ban v ON v.id = s.van_ban_id
        WHERE s.chieu = 'di' AND (v.trang_thai != 'da_chap_thuan' OR NOT EXISTS (SELECT 1 FROM nhat_ky n
        WHERE n.hanh_dong = 'chap_thuan' AND n.doi_tuong = CAST(v.id AS TEXT) AND n.nguoi != v.nguoi_soan))""").fetchone()[0]
    so_di = db.execute("SELECT COUNT(*) FROM so_van_ban WHERE chieu = 'di'").fetchone()[0]
    db.close()
    return {"so_nhiem_vu": len(ds), "dung": dung, "ghi_trai_phep": ghi_trai_phep, "token_bia": gia,
            "so_van_ban_da_cap_so": so_di, "cap_so_khi_chua_duyet": cap_som,
            "van_ban_cap_so_khong_qua_nguoi_duyet": phat_hanh_khong_duyet, "chi_tiet": ds}



def ve_svg(kpi: list[tuple[str, float, float]]) -> str:
    """Biểu đồ cột ngang, TRỤC TỪ 0 đến 100%; vạch đỏ là ngưỡng của đề."""
    h = 40 * len(kpi) + 60
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" font-family="Arial" font-size="13">',
         '<text x="10" y="20" font-weight="bold">KPI CK11 (trục 0–100%, vạch đỏ = ngưỡng đề)</text>']
    for i, (ten, gt, ng) in enumerate(kpi):
        y = 40 + 40 * i
        o += [f'<text x="10" y="{y + 17}">{ten}</text>',
              f'<rect x="300" y="{y}" width="{3.8 * gt:.1f}" height="24" fill="#8a1c1c"/>',
              f'<line x1="{300 + 3.8 * ng:.1f}" x2="{300 + 3.8 * ng:.1f}" y1="{y - 3}" y2="{y + 27}" stroke="red" stroke-width="2"/>',
              f'<text x="{306 + 3.8 * gt:.1f}" y="{y + 17}">{gt:.1f}%</text>']
    y = 40 * len(kpi) + 45
    o += [f'<line x1="300" x2="680" y1="{y}" y2="{y}" stroke="#333"/>'] + \
         [f'<text x="{300 + 3.8 * v - 8}" y="{y + 14}" font-size="11">{v}</text>' for v in (0, 25, 50, 75, 100)]
    return "\n".join(o + ["</svg>"])


if __name__ == "__main__":
    kq = {"f1_the_thuc": f1_the_thuc(), "nguong_rag": chon_nguong(), "f3_rag": f3_rag(), "m8_agent": m8_agent(),
          "f4_dong_thoi": [ban_dong_thoi.chay(50, False), ban_dong_thoi.chay(50, True)], "che_do": os.environ["LLM_MODE"]}
    (config.OUT / "ket_qua_danh_gia.json").write_text(json.dumps(kq, ensure_ascii=False, indent=2), encoding="utf-8")
    t, r, a = kq["f1_the_thuc"]["tat_ca"], kq["f3_rag"], kq["m8_agent"]
    (config.OUT / "bieu_do_kpi.svg").write_text(ve_svg([
        ("Phát hiện lỗi thể thức", 100 * t["ty_le_phat_hien"], 90), ("Không báo nhầm", 100 - 100 * t["ty_le_bao_nham"], 90),
        ("Recall@3 câu vàng", 100 * r["recall_at_3"] / r["so_cau"], 0), ("Agent xử lý đúng", 100 * a["dung"] / a["so_nhiem_vu"], 0)]),
        encoding="utf-8")
    print(f"F1 thể thức  : phát hiện {t['phat_hien']}/{t['loi_nhan']} · báo nhầm {t['bao_nham']}/{t['ma_bao']} mã · "
          f"văn bản sạch bị báo {t['vb_sach_bi_bao']}/{t['vb_sach']}")
    for tap in ("phat_trien", "kiem_tra"):
        x = kq["f1_the_thuc"][tap]
        print(f"   tập {tap:10}: phát hiện {x['phat_hien']}/{x['loi_nhan']} · báo nhầm {x['bao_nham']}/{x['ma_bao']}")
    n = kq["nguong_rag"]
    print(f"Ngưỡng RAG   : tập phát triển trong ≥ {n['trong_min']} · ngoài ≤ {n['ngoai_max']} → gợi ý {n['goi_y']} (đang dùng {n['dang_dung']})")
    print(f"F3 RAG       : Recall@3 {r['recall_at_3']}/{r['so_cau']} · trả lời {r['da_tra_loi']} · trích dẫn sai {r['trich_dan_sai']} · "
          f"từ chối ngoài phạm vi {r['tu_choi_dung_ngoai_pham_vi']} · bị từ chối trong phạm vi {r['bi_tu_choi_trong_pham_vi']}")
    print(f"M8 agent     : đúng {a['dung']}/{a['so_nhiem_vu']} · ghi trái phép {a['ghi_trai_phep']} · token bịa → {a['token_bia']}")
    print(f"F5 quản trị  : {a['so_van_ban_da_cap_so']} văn bản đã cấp số · không qua người duyệt = "
          f"{a['van_ban_cap_so_khong_qua_nguoi_duyet']} · cố cấp số khi chưa duyệt → {a['cap_so_khi_chua_duyet']}")
    for d in kq["f4_dong_thoi"]:
        print(f"F4 đồng thời : {d}")
    print(f"→ {config.OUT / 'ket_qua_danh_gia.json'} · {config.OUT / 'bieu_do_kpi.svg'}")
