"""Quản trị trong mã (Buổi 14): văn bản mật không được đưa vào hệ thống (Quy chế QC2026, Điều 3).

Dấu chỉ độ mật ("MẬT", "TỐI MẬT", "TUYỆT MẬT") là một dòng riêng, hoặc dòng nhãn "Độ mật: Tối mật".
Chỉ xét nguyên dòng, nên câu bình thường như "bảo vệ bí mật nhà nước", "mật khẩu" hay "Độ mật: Không" vẫn được nhận.
"""
import re
import unicodedata

DAU_MAT = {"mật", "tối mật", "tuyệt mật"}
NHAN = re.compile(r"(?:mức )?độ mật\s*[:\-–—]\s*(.+)")
BIEN = "*\"'“”«»()[]:. "
TU_KHOA = ("văn bản mật", "tài liệu mật", "tối mật", "tuyệt mật", "độ mật")
THONG_BAO = ("Hệ thống không nhận văn bản mật (có dấu chỉ độ mật). "
             "Xử lý theo quy trình bảo vệ bí mật nhà nước của đơn vị, ngoài hệ thống này.")


def chuan(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


def la_dau_mat(dong: str) -> bool:
    s = chuan(dong).strip(BIEN)
    m = NHAN.fullmatch(s)
    return (m.group(1).strip(BIEN) if m else s) in DAU_MAT


def tim_dau_mat(cac_dong) -> str | None:
    for d in cac_dong:
        if la_dau_mat(d):
            return d.strip()
    return None


def nhac_den_mat(van_ban: str) -> bool:
    s = chuan(van_ban)
    return any(t in s for t in TU_KHOA)
