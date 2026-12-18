"""F5 — Luồng trình duyệt nhiều bước. Không có bước "phát hành"; AI không ký, không tự duyệt (Buổi 14).

  du_thao --nop(người soạn)--> cho_kiem_soat --duyet(kiem_soat)--> cho_lanh_dao --chap_thuan(lanh_dao)--> da_chap_thuan
  cho_kiem_soat / cho_lanh_dao --tra_lai--> du_thao
Thứ tự báo lỗi: KHONG_CO_VAN_BAN → SAI_VAI_TRO → TU_DUYET → SAI_TRANG_THAI.
Chuyển trạng thái bằng UPDATE … WHERE trang_thai = <cũ>: hai người bấm cùng lúc chỉ một người thành công.
"""
import json

from . import db as csdl
from .db import LoiNghiepVu

LUAT = {  # hành động: (vai trò được phép, {trạng thái đi → trạng thái đến})
    "nop": ({"soan", "kiem_soat", "lanh_dao"}, {"du_thao": "cho_kiem_soat"}),
    "duyet": ({"kiem_soat"}, {"cho_kiem_soat": "cho_lanh_dao"}),
    "chap_thuan": ({"lanh_dao"}, {"cho_lanh_dao": "da_chap_thuan"}),
    "tra_lai": ({"kiem_soat", "lanh_dao"}, {"cho_kiem_soat": "du_thao", "cho_lanh_dao": "du_thao"}),
}
BUOC_CUA = {"kiem_soat": "cho_kiem_soat", "lanh_dao": "cho_lanh_dao"}


def tao(db, nguoi: str, loai: str, trich_yeu: str, noi_dung: dict) -> dict:
    vai = csdl_vai_tro(db, nguoi)
    if vai == "van_thu":
        raise LoiNghiepVu(403, "SAI_VAI_TRO")
    luc = csdl.bay_gio().isoformat(timespec="seconds")
    cur = db.execute("INSERT INTO van_ban(loai, trich_yeu, noi_dung, nguoi_soan, tao_luc, cap_nhat_luc) "
                     "VALUES (?, ?, ?, ?, ?, ?)", (loai, trich_yeu, json.dumps(noi_dung, ensure_ascii=False),
                                                   nguoi, luc, luc))
    csdl.ghi_nhat_ky(db, nguoi, "tao_du_thao", cur.lastrowid, {"loai": loai})
    return lay(db, cur.lastrowid)


def csdl_vai_tro(db, nguoi):
    r = db.execute("SELECT vai_tro FROM nguoi_dung WHERE ma = ?", (nguoi,)).fetchone()
    if r is None:
        raise LoiNghiepVu(403, "KHONG_CO_NGUOI_DUNG")
    return r["vai_tro"]


def lay(db, id_: int) -> dict:
    r = db.execute("SELECT * FROM van_ban WHERE id = ?", (id_,)).fetchone()
    if r is None:
        raise LoiNghiepVu(404, "KHONG_CO_VAN_BAN")
    so = db.execute("SELECT nam, so FROM so_van_ban WHERE van_ban_id = ? AND chieu = 'di'", (id_,)).fetchone()
    return {**dict(r), "noi_dung": json.loads(r["noi_dung"]), "so_di": dict(so) if so else None}


def chuyen(db, nguoi: str, id_: int, hanh_dong: str, y_kien: str = "") -> dict:
    vb = lay(db, id_)                                                   # 404
    vai = csdl_vai_tro(db, nguoi)
    duoc_phep, buoc = LUAT[hanh_dong]
    if vai not in duoc_phep or (hanh_dong == "nop" and vb["nguoi_soan"] != nguoi):
        raise LoiNghiepVu(403, "SAI_VAI_TRO")
    if hanh_dong != "nop" and vb["nguoi_soan"] == nguoi:
        raise LoiNghiepVu(403, "TU_DUYET")
    tu = vb["trang_thai"]
    if tu not in buoc or (hanh_dong == "tra_lai" and BUOC_CUA[vai] != tu):
        raise LoiNghiepVu(409, "SAI_TRANG_THAI")
    den = buoc[tu]
    cur = db.execute("UPDATE van_ban SET trang_thai = ?, cap_nhat_luc = ? WHERE id = ? AND trang_thai = ?",
                     (den, csdl.bay_gio().isoformat(timespec="seconds"), id_, tu))
    if cur.rowcount == 0:
        raise LoiNghiepVu(409, "SAI_TRANG_THAI")
    csdl.ghi_nhat_ky(db, nguoi, hanh_dong, id_, {"tu": tu, "den": den, "y_kien": y_kien})
    return lay(db, id_)
