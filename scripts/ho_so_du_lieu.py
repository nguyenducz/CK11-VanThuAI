"""Hồ sơ dữ liệu (Buổi 8): 4 phép kiểm trên bộ mẫu trước khi dùng để đánh giá.
Chạy: python scripts/ho_so_du_lieu.py   (sau python scripts/sinh_du_lieu_mau.py)"""
import csv
import hashlib
from collections import Counter

import _goc  # noqa: F401
from app import config
from app.kiem_tra_the_thuc import MA_LOI

dong = list(csv.DictReader(open(config.DATA / "nhan_mau.csv", encoding="utf-8")))
tep = sorted((config.DATA / "mau_docx").glob("*.docx"))
bam = Counter(hashlib.sha256(p.read_bytes()).hexdigest() for p in tep)
nhan = Counter(m for d in dong for m in d["loi_mong_doi"].split(";") if m)
kiem = [
    ("1. Số lượng", len(dong) == len(tep) == 40 and sum(bool(d["loi_mong_doi"]) for d in dong) == 25,
     f"{len(dong)} dòng nhãn, {len(tep)} tệp, {sum(bool(d['loi_mong_doi']) for d in dong)} văn bản có lỗi"),
    ("2. Thiếu giá trị", all(d["tep"] and d["loai"] and d["tap"] for d in dong), "mọi dòng đủ tep/loai/tap"),
    ("3. Trùng lặp", max(bam.values()) == 1 and len({d["tep"] for d in dong}) == len(dong), "không tệp nào trùng nội dung (SHA-256)"),
    ("4. Miền giá trị", set(nhan) <= set(MA_LOI) and {d["tap"] for d in dong} == {"phat_trien", "kiem_tra"},
     "phân bố nhãn: " + ", ".join(f"{k}={v}" for k, v in sorted(nhan.items()))),
]
for ten, dat, mo_ta in kiem:
    print(f"{'ĐẠT ' if dat else 'LỖI '} {ten}: {mo_ta}")
print("Phân bố loại:", dict(Counter(d["loai"] for d in dong)), "· tập:", dict(Counter(d["tap"] for d in dong)))
