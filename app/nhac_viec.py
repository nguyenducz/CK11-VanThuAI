"""M9 — Tác vụ nhắc việc theo lịch, CHẠY LẠI AN TOÀN (Buổi 9; QC2026 Điều 5).

Mỗi văn bản đang chờ duyệt nhận tối đa một bản ghi mỗi ngày cho mỗi bước: khóa
"<id>:<trạng thái>:<ngày>" là UNIQUE nên chạy lại trong ngày không sinh bản ghi mới.
Chờ quá NGUONG_QUA_HAN_GIO giờ → hàng NGOẠI LỆ cho văn thư. Không gửi thư điện tử tự động.
Lập lịch: cron/Task Scheduler gọi `python scripts/chay_nhac_viec.py` mỗi sáng.
"""
from datetime import datetime

from . import config, db as csdl


def chay(db, nguoi: str = "lich") -> dict:
    bay_gio = csdl.bay_gio()
    moi = {"nhac": 0, "ngoai_le": 0}
    for vb in db.execute("SELECT id, trang_thai, cap_nhat_luc FROM van_ban "
                         "WHERE trang_thai IN ('cho_kiem_soat', 'cho_lanh_dao') ORDER BY id").fetchall():
        gio = (bay_gio - datetime.fromisoformat(vb["cap_nhat_luc"])).total_seconds() / 3600
        loai = "ngoai_le" if gio > config.NGUONG_QUA_HAN_GIO else "nhac"
        cur = db.execute("INSERT OR IGNORE INTO nhac_viec(khoa, van_ban_id, loai, noi_dung, tao_luc) VALUES (?,?,?,?,?)",
                         (f"{vb['id']}:{vb['trang_thai']}:{bay_gio.date()}", vb["id"], loai,
                          f"Văn bản {vb['id']} chờ ở bước {vb['trang_thai']} {gio:.0f} giờ",
                          bay_gio.isoformat(timespec="seconds")))
        moi[loai] += cur.rowcount
    csdl.ghi_nhat_ky(db, nguoi, "chay_nhac_viec", "", moi)
    return {"moi": moi, "hang_ngoai_le": [dict(r) for r in db.execute(
        "SELECT * FROM nhac_viec WHERE loai = 'ngoai_le' ORDER BY id DESC LIMIT 50")]}
