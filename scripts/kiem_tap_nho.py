"""Kiểm tay bằng SQL trên TẬP NHỎ (Buổi 8): tính chỉ số bằng SQL rồi so với số đếm tay ghi sẵn ở đây.

Tập nhỏ = 5 văn bản đầu VB001–VB005. Đếm tay từ quy tắc cài lỗi (scripts/sinh_du_lieu_mau.py) và data/nhan_mau.csv;
người kiểm mở từng tệp trong Word để xác nhận trước khi ký vào docs/chi_so.md:
  VB001 LE_TRAI, QUOC_HIEU · VB002 PHONG_CHU · VB003 NOI_NHAN · VB004 QUOC_HIEU, KHO_GIAY · VB005 NGAY_THANG
  → 7 lỗi có nhãn; kỳ vọng phát hiện 7/7, báo nhầm 0.
Chạy: python scripts/kiem_tap_nho.py
"""
import csv
import sqlite3

import _goc  # noqa: F401
from app import config, kiem_tra_the_thuc

DEM_TAY = {"loi_nhan": 7, "phat_hien": 7, "bao_nham": 0}

k = sqlite3.connect(":memory:")
k.executescript("CREATE TABLE nhan(tep TEXT, ma TEXT, UNIQUE(tep, ma)); CREATE TABLE bao(tep TEXT, ma TEXT, UNIQUE(tep, ma));")
for r in list(csv.DictReader(open(config.DATA / "nhan_mau.csv", encoding="utf-8")))[:5]:
    k.executemany("INSERT INTO nhan VALUES (?, ?)", [(r["tep"], m) for m in r["loi_mong_doi"].split(";") if m])
    loi = kiem_tra_the_thuc.kiem_tra((config.DATA / "mau_docx" / r["tep"]).read_bytes())["loi"]
    k.executemany("INSERT OR IGNORE INTO bao VALUES (?, ?)", [(r["tep"], x["ma"]) for x in loi])
sql = {
    "loi_nhan": "SELECT COUNT(*) FROM nhan",
    "phat_hien": "SELECT COUNT(*) FROM nhan n JOIN bao b USING (tep, ma)",
    "bao_nham": "SELECT COUNT(*) FROM bao b LEFT JOIN nhan n USING (tep, ma) WHERE n.tep IS NULL",
}
for ten, cau in sql.items():
    v = k.execute(cau).fetchone()[0]
    print(f"{ten:10} SQL={v} · đếm tay={DEM_TAY[ten]} · {'KHỚP' if v == DEM_TAY[ten] else 'LỆCH'}")
