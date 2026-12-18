"""Thí nghiệm đồng thời (Buổi 4): N yêu cầu cấp số đi + N yêu cầu vào sổ đến CÙNG LÚC.

Chạy:  python scripts/ban_dong_thoi.py 50
So sánh hai bản: AN TOÀN (BEGIN IMMEDIATE + bộ đếm) và SAI có chủ đích (MO_PHONG_KHE_HO=1: đọc MAX rồi mới ghi).
Kỳ vọng bản an toàn: 0 số trùng, 0 yêu cầu thất bại, dãy 1..N liền mạch mỗi chiều.
Mỗi bản chạy trên một CSDL tạm riêng, không đụng out/app.db.
"""
import os
import sys
import tempfile
import threading

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "dong_thoi.db")
os.environ.setdefault("LLM_MODE", "offline")
import _goc  # noqa: E402,F401
from app import db as csdl, so_van_ban  # noqa: E402
from app.db import LoiNghiepVu  # noqa: E402


def chuan_bi(n: int) -> list[int]:
    db = csdl.ket_noi()
    csdl.nap_nguoi_dung(db)
    for b in ["so_van_ban", "bo_dem", "van_ban"]:
        db.execute(f"DELETE FROM {b}")
    ids = []
    for i in range(n):
        cur = db.execute("INSERT INTO van_ban(loai, trich_yeu, noi_dung, trang_thai, nguoi_soan, tao_luc, cap_nhat_luc) "
                         "VALUES ('thong_bao', ?, '{}', 'da_chap_thuan', 'CB01', '2026-12-18', '2026-12-18')", (f"VB {i}",))
        ids.append(cur.lastrowid)
    db.close()
    return ids


def chay(n: int = 50, khe_ho: bool = False) -> dict:
    os.environ["MO_PHONG_KHE_HO"] = "1" if khe_ho else "0"
    ids = chuan_bi(n)
    loi, cua = [], threading.Barrier(2 * n)

    def mot(viec):
        db = csdl.ket_noi()
        cua.wait()                                     # mọi luồng xuất phát cùng lúc
        try:
            viec(db)
        except LoiNghiepVu as e:
            loi.append(e.chi_tiet)
        finally:
            db.close()

    viec = [lambda db, i=i: so_van_ban.cap_so_di(db, "VT01", i) for i in ids] + \
           [lambda db, i=i: so_van_ban.vao_so_den(db, "VT01", "Bộ (mô phỏng)", f"{i}/BMP", "2026-12-18", "Về việc")
            for i in range(n)]
    luong = [threading.Thread(target=mot, args=(v,)) for v in viec]
    for t in luong:
        t.start()
    for t in luong:
        t.join()
    os.environ["MO_PHONG_KHE_HO"] = "0"
    db = csdl.ket_noi()
    kq = {"ban": "sai_co_chu_dich" if khe_ho else "an_toan", "so_yeu_cau": 2 * n, "that_bai": len(loi)}
    for chieu in ("di", "den"):
        so = [r[0] for r in db.execute("SELECT so FROM so_van_ban WHERE chieu = ? ORDER BY so", (chieu,))]
        kq[f"trung_{chieu}"] = len(so) - len(set(so))
        kq[f"lien_mach_{chieu}"] = so == list(range(1, len(so) + 1)) and len(so) == n
    db.close()
    return kq


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    for khe_ho in (False, True):
        print(chay(n, khe_ho))
