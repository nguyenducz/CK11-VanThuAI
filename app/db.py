"""Cơ sở dữ liệu SQLite: lược đồ, ràng buộc nghiệp vụ, nạp người dùng mô phỏng (Buổi 3, 4)."""
import csv
import json
import sqlite3
from datetime import datetime

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS nguoi_dung(ma TEXT PRIMARY KEY, ho_ten TEXT NOT NULL,
    vai_tro TEXT NOT NULL CHECK (vai_tro IN ('soan','kiem_soat','lanh_dao','van_thu')));
CREATE TABLE IF NOT EXISTS van_ban(id INTEGER PRIMARY KEY AUTOINCREMENT,
    loai TEXT NOT NULL CHECK (loai IN ('quyet_dinh','thong_bao','to_trinh','ke_hoach')),
    trich_yeu TEXT NOT NULL CHECK (length(trim(trich_yeu)) > 0),
    noi_dung TEXT NOT NULL,                       -- JSON các trường của dự thảo
    trang_thai TEXT NOT NULL DEFAULT 'du_thao'
        CHECK (trang_thai IN ('du_thao','cho_kiem_soat','cho_lanh_dao','da_chap_thuan')),  -- không có 'phat_hanh'
    nguoi_soan TEXT NOT NULL REFERENCES nguoi_dung(ma),
    tao_luc TEXT NOT NULL, cap_nhat_luc TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bo_dem(nam INTEGER, chieu TEXT CHECK (chieu IN ('di','den')),
    gia_tri INTEGER NOT NULL CHECK (gia_tri > 0), PRIMARY KEY (nam, chieu));
CREATE TABLE IF NOT EXISTS so_van_ban(id INTEGER PRIMARY KEY AUTOINCREMENT, nam INTEGER NOT NULL,
    chieu TEXT NOT NULL CHECK (chieu IN ('di','den')), so INTEGER NOT NULL CHECK (so > 0),
    van_ban_id INTEGER REFERENCES van_ban(id), co_quan_gui TEXT, so_ky_hieu_goc TEXT, ngay_den TEXT,
    trich_yeu TEXT NOT NULL, nguoi_ghi TEXT NOT NULL, ghi_luc TEXT NOT NULL,
    UNIQUE (nam, chieu, so), UNIQUE (van_ban_id, chieu), UNIQUE (co_quan_gui, so_ky_hieu_goc));
CREATE TABLE IF NOT EXISTS hanh_dong_cho(id TEXT PRIMARY KEY, nguoi_dung TEXT NOT NULL, cong_cu TEXT NOT NULL,
    tham_so TEXT NOT NULL, het_han REAL NOT NULL,
    trang_thai TEXT NOT NULL DEFAULT 'cho' CHECK (trang_thai IN ('cho','da_lam','tu_choi')));
CREATE TABLE IF NOT EXISTS nhac_viec(id INTEGER PRIMARY KEY AUTOINCREMENT, khoa TEXT NOT NULL UNIQUE,
    van_ban_id INTEGER, loai TEXT NOT NULL CHECK (loai IN ('nhac','ngoai_le')), noi_dung TEXT, tao_luc TEXT);
CREATE TABLE IF NOT EXISTS nhat_ky(id INTEGER PRIMARY KEY AUTOINCREMENT, luc TEXT NOT NULL,
    nguoi TEXT, hanh_dong TEXT NOT NULL, doi_tuong TEXT, chi_tiet TEXT);
CREATE TRIGGER IF NOT EXISTS nhat_ky_khong_sua BEFORE UPDATE ON nhat_ky
    BEGIN SELECT RAISE(ABORT, 'nhat_ky chi ghi them'); END;
CREATE TRIGGER IF NOT EXISTS nhat_ky_khong_xoa BEFORE DELETE ON nhat_ky
    BEGIN SELECT RAISE(ABORT, 'nhat_ky chi ghi them'); END;
"""


def bay_gio() -> datetime:
    return datetime.fromisoformat(config.THOI_DIEM) if config.THOI_DIEM else datetime.now()


def ket_noi(path: str | None = None) -> sqlite3.Connection:
    """Mỗi yêu cầu một kết nối; isolation_level=None: tự quản lý giao dịch bằng BEGIN IMMEDIATE khi cần."""
    db = sqlite3.connect(path or config.DB_PATH, check_same_thread=False, isolation_level=None, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA busy_timeout=15000")
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    return db


def nap_nguoi_dung(db: sqlite3.Connection) -> int:
    with open(config.DATA / "nguoi_dung.csv", encoding="utf-8") as f:
        dong = list(csv.DictReader(f))
    db.executemany("INSERT OR IGNORE INTO nguoi_dung(ma, ho_ten, vai_tro) VALUES (:ma, :ho_ten, :vai_tro)", dong)
    return db.execute("SELECT COUNT(*) FROM nguoi_dung").fetchone()[0]


def ghi_nhat_ky(db, nguoi, hanh_dong, doi_tuong="", chi_tiet=None):
    db.execute("INSERT INTO nhat_ky(luc, nguoi, hanh_dong, doi_tuong, chi_tiet) VALUES (?,?,?,?,?)",
               (bay_gio().isoformat(timespec="seconds"), nguoi, hanh_dong, str(doi_tuong),
                json.dumps(chi_tiet, ensure_ascii=False) if chi_tiet is not None else ""))


class LoiNghiepVu(Exception):
    """Lỗi nghiệp vụ có mã HTTP; API chuyển thành HTTPException(ma, chi_tiet)."""
    def __init__(self, ma: int, chi_tiet: str):
        super().__init__(chi_tiet)
        self.ma, self.chi_tiet = ma, chi_tiet
