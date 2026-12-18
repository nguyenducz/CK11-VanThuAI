"""F4 — Sổ văn bản đi/đến, cấp số tự động, duy nhất khi đồng thời (Buổi 4).

Bảo đảm:
  - Đọc bộ đếm, tăng và ghi sổ trong MỘT giao dịch BEGIN IMMEDIATE (khóa ghi ngay từ đầu):
    hai yêu cầu cùng lúc không thể đọc cùng một giá trị.
  - UNIQUE(nam, chieu, so) là lưới an toàn cuối cùng trong CSDL.
  - Văn bản đi chỉ cấp số khi đã được lãnh đạo chấp thuận (QC2026 Điều 2). Ghi sổ ≠ phát hành.
Thứ tự báo lỗi: SAI_VAI_TRO → KHONG_CO_VAN_BAN → CHUA_CHAP_THUAN → DA_CAP_SO.
"""
import os
import sqlite3
import time

from . import config, db as csdl
from .db import LoiNghiepVu
from .soan_thao import MAU


def _vai_tro(db, nguoi):
    r = db.execute("SELECT vai_tro FROM nguoi_dung WHERE ma = ?", (nguoi,)).fetchone()
    if r is None or r["vai_tro"] != "van_thu":
        raise LoiNghiepVu(403, "SAI_VAI_TRO")


def _so_tiep(db, nam: int, chieu: str) -> int:
    if os.getenv("MO_PHONG_KHE_HO") == "1":     # CHỈ cho thí nghiệm: bản SAI đọc MAX rồi mới ghi
        n = db.execute("SELECT COALESCE(MAX(so), 0) FROM so_van_ban WHERE nam = ? AND chieu = ?",
                       (nam, chieu)).fetchone()[0]
        time.sleep(0.02)
        return n + 1
    db.execute("INSERT INTO bo_dem(nam, chieu, gia_tri) VALUES (?, ?, 1) "
               "ON CONFLICT(nam, chieu) DO UPDATE SET gia_tri = gia_tri + 1", (nam, chieu))
    return db.execute("SELECT gia_tri FROM bo_dem WHERE nam = ? AND chieu = ?", (nam, chieu)).fetchone()[0]


def _bat_dau(db):
    if os.getenv("MO_PHONG_KHE_HO") != "1":     # bản sai không mở giao dịch: lộ khe hở đọc-rồi-ghi
        db.execute("BEGIN IMMEDIATE")


def _ket_thuc(db, lenh):
    if db.in_transaction:
        db.execute(lenh)


def ky_hieu(so: int, loai: str) -> str:
    return f"{so:02d}/{MAU[loai][1]}-{config.VIET_TAT}"          # NĐ30 II.3: số dưới 10 ghi thêm 0


def cap_so_di(db: sqlite3.Connection, nguoi: str, van_ban_id: int) -> dict:
    _vai_tro(db, nguoi)
    vb = db.execute("SELECT * FROM van_ban WHERE id = ?", (van_ban_id,)).fetchone()
    if vb is None:
        raise LoiNghiepVu(404, "KHONG_CO_VAN_BAN")
    if vb["trang_thai"] != "da_chap_thuan":
        raise LoiNghiepVu(409, "CHUA_CHAP_THUAN")
    nam = csdl.bay_gio().year
    _bat_dau(db)
    try:
        if db.execute("SELECT 1 FROM so_van_ban WHERE van_ban_id = ? AND chieu = 'di'", (van_ban_id,)).fetchone():
            raise LoiNghiepVu(409, "DA_CAP_SO")
        so = _so_tiep(db, nam, "di")
        db.execute("INSERT INTO so_van_ban(nam, chieu, so, van_ban_id, trich_yeu, nguoi_ghi, ghi_luc) "
                   "VALUES (?, 'di', ?, ?, ?, ?, ?)",
                   (nam, so, van_ban_id, vb["trich_yeu"], nguoi, csdl.bay_gio().isoformat(timespec="seconds")))
        kh = ky_hieu(so, vb["loai"])
        csdl.ghi_nhat_ky(db, nguoi, "cap_so_di", van_ban_id, {"so": kh})
        _ket_thuc(db, "COMMIT")
    except sqlite3.IntegrityError:
        _ket_thuc(db, "ROLLBACK")
        raise LoiNghiepVu(409, "TRUNG_SO")
    except Exception:
        _ket_thuc(db, "ROLLBACK")
        raise
    return {"nam": nam, "chieu": "di", "so": so, "ky_hieu": kh, "van_ban_id": van_ban_id}


def vao_so_den(db: sqlite3.Connection, nguoi: str, co_quan_gui: str, so_ky_hieu_goc: str,
               ngay_den: str, trich_yeu: str) -> dict:
    _vai_tro(db, nguoi)
    nam = csdl.bay_gio().year
    _bat_dau(db)
    try:
        if db.execute("SELECT 1 FROM so_van_ban WHERE co_quan_gui = ? AND so_ky_hieu_goc = ?",
                      (co_quan_gui, so_ky_hieu_goc)).fetchone():
            raise LoiNghiepVu(409, "DA_VAO_SO")
        so = _so_tiep(db, nam, "den")
        db.execute("INSERT INTO so_van_ban(nam, chieu, so, co_quan_gui, so_ky_hieu_goc, ngay_den, trich_yeu, "
                   "nguoi_ghi, ghi_luc) VALUES (?, 'den', ?, ?, ?, ?, ?, ?, ?)",
                   (nam, so, co_quan_gui, so_ky_hieu_goc, ngay_den, trich_yeu, nguoi,
                    csdl.bay_gio().isoformat(timespec="seconds")))
        csdl.ghi_nhat_ky(db, nguoi, "vao_so_den", f"{co_quan_gui} {so_ky_hieu_goc}", {"so_den": so})
        _ket_thuc(db, "COMMIT")
    except sqlite3.IntegrityError:
        _ket_thuc(db, "ROLLBACK")
        raise LoiNghiepVu(409, "TRUNG_SO")
    except Exception:
        _ket_thuc(db, "ROLLBACK")
        raise
    return {"nam": nam, "chieu": "den", "so": so, "co_quan_gui": co_quan_gui, "so_ky_hieu_goc": so_ky_hieu_goc}


def danh_sach(db, nam: int | None = None, chieu: str | None = None) -> list[dict]:
    sql, ts = "SELECT * FROM so_van_ban WHERE 1 = 1", []
    if nam:
        sql += " AND nam = ?"; ts.append(nam)
    if chieu:
        sql += " AND chieu = ?"; ts.append(chieu)
    return [dict(r) for r in db.execute(sql + " ORDER BY nam, chieu, so", ts)]
