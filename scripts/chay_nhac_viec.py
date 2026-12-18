"""Tác vụ theo lịch (Buổi 9): chạy nhắc việc trên out/app.db. Chạy lại bao nhiêu lần trong ngày cũng an toàn.
Lập lịch ví dụ — Linux cron: `0 7 * * 1-5 cd /srv/ck11 && .venv/bin/python scripts/chay_nhac_viec.py`
                Windows: schtasks /create /tn CK11_NhacViec /sc weekly /d MON,TUE,WED,THU,FRI /st 07:00 /tr "<python> scripts\\chay_nhac_viec.py"
"""
import _goc  # noqa: F401
from app import db as csdl, nhac_viec

if __name__ == "__main__":
    db = csdl.ket_noi()
    csdl.nap_nguoi_dung(db)
    kq = nhac_viec.chay(db, "lich")
    print(f"Mới: {kq['moi']['nhac']} nhắc · {kq['moi']['ngoai_le']} ngoại lệ · hàng ngoại lệ hiện có {len(kq['hang_ngoai_le'])}")
    db.close()
