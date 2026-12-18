"""F1 — Kiểm tra thể thức tệp .docx theo một tập con khai báo của Phụ lục I, NĐ 30/2020/NĐ-CP.

12 mã lỗi tự động; mỗi lỗi có vị trí (section / đoạn / bảng-hàng-ô theo cấu trúc OOXML, không đoán số trang)
và điều khoản trích dẫn. Phông được xét theo giá trị HIỆU LỰC (run → style → style kế thừa).
Tệp chỉ xử lý trong bộ nhớ, không lưu (QC2026 Điều 4).
"""
import re
import zipfile
from io import BytesIO

from docx import Document
from docx.oxml.ns import qn

from . import bao_mat
from .db import LoiNghiepVu
from .soan_thao import MAU

NGUON = "https://datafiles.chinhphu.vn/cpp/files/vbpq/2020/03/30.signed.pdf"
PL = "NĐ 30/2020/NĐ-CP, Phụ lục I, Phần I, "
MA_LOI = ["KHO_GIAY", "LE_TREN", "LE_DUOI", "LE_TRAI", "LE_PHAI", "PHONG_CHU",
          "QUOC_HIEU", "TIEU_NGU", "SO_KY_HIEU", "NGAY_THANG", "TEN_LOAI", "NOI_NHAN"]
GIOI_HAN_TEP = 5 * 1024 * 1024


def _moi_doan(d):
    """Mọi đoạn w:p trong thân (kể cả bảng, hộp chữ), đầu trang, chân trang — dùng để dò dấu mật."""
    goc = [d.element.body] + [p.element for p in d.part.package.iter_parts()
                              if re.search(r"/word/(header|footer)\d*\.xml$", str(p.partname))]
    for g in goc:
        for p in g.iter(qn("w:p")):
            yield "".join(t.text or "" for t in p.iter(qn("w:t")))


def _thuoc_tinh(d):
    p = d.core_properties
    yield from (p.title or "", p.subject or "", p.category or "", p.content_status or "")
    yield from re.split(r"[;,]", p.keywords or "")


def _doan(khoi, tien_to="Đoạn"):
    for i, p in enumerate(khoi.paragraphs, 1):
        yield f"{tien_to} {i}", p
    for ib, b in enumerate(khoi.tables, 1):
        da_xet = set()
        for ih, hang in enumerate(b.rows, 1):
            for io, o in enumerate(hang.cells, 1):
                if o._tc in da_xet:                 # ô gộp chỉ xét một lần
                    continue
                da_xet.add(o._tc)
                yield from _doan(o, f"Bảng {ib}, hàng {ih}, ô {io}, đoạn")


def _phong_hieu_luc(run, doan):
    if run.font.name:
        return run.font.name
    for st in (run.style, doan.style):
        thay = set()
        while st is not None and st.style_id not in thay:
            thay.add(st.style_id)
            if st.font.name:
                return st.font.name
            st = st.base_style
    return None


def mo_docx(raw: bytes):
    if len(raw) > GIOI_HAN_TEP:
        raise LoiNghiepVu(413, "TEP_QUA_LON")
    try:
        with zipfile.ZipFile(BytesIO(raw)) as z:
            ds = z.infolist()
            if len(ds) > 2000 or sum(i.file_size for i in ds) > 25 * 1024 * 1024:
                raise ValueError("bom nén")
            if "word/document.xml" not in z.namelist() or any("vbaProject" in i.filename for i in ds):
                raise ValueError("không phải docx thường")
        return Document(BytesIO(raw))
    except Exception:
        raise LoiNghiepVu(422, "TEP_KHONG_HOP_LE")


def kiem_tra(raw: bytes) -> dict:
    d = mo_docx(raw)
    if bao_mat.tim_dau_mat(_moi_doan(d)) or bao_mat.tim_dau_mat(_thuoc_tinh(d)):
        raise LoiNghiepVu(422, "VAN_BAN_MAT")
    loi = []

    def them(ma, vi_tri, mo_ta, muc):
        loi.append({"ma": ma, "vi_tri": vi_tri, "mo_ta": mo_ta, "dieu_khoan": PL + muc, "nguon": NGUON})

    for i, s in enumerate(d.sections, 1):
        vt = f"Section {i}"
        if s.page_width is None or s.page_height is None:
            them("KHO_GIAY", vt, "Không khai báo khổ giấy; yêu cầu A4 210 × 297 mm.", "I.1")
        elif sorted([round(s.page_width.mm, 1), round(s.page_height.mm, 1)]) != [210.0, 297.0]:
            them("KHO_GIAY", vt, "Khổ giấy không phải A4 (210 × 297 mm).", "I.1")
        for ten, thap, cao, nhan in [("top", 20, 25, "TREN"), ("bottom", 20, 25, "DUOI"),
                                     ("left", 30, 35, "TRAI"), ("right", 15, 20, "PHAI")]:
            le = getattr(s, ten + "_margin")
            mm = None if le is None else round(le.mm, 1)
            if mm is None or not thap <= mm <= cao:
                them("LE_" + nhan, vt, f"Lề {nhan.lower()}: {mm if mm is not None else 'không khai báo'} mm; "
                                       f"yêu cầu {thap}–{cao} mm.", "I.3")
    cac_doan = list(_doan(d))
    for i, s in enumerate(d.sections, 1):
        for nhan, phan in [("đầu trang", s.header), ("chân trang", s.footer),
                           ("đầu trang đầu", s.first_page_header), ("chân trang đầu", s.first_page_footer)]:
            cac_doan += list(_doan(phan, f"Section {i}, {nhan}, đoạn"))
    for vt, p in cac_doan:
        sai = sorted({x for x in (_phong_hieu_luc(r, p) for r in p.runs if r.text.strip())
                      if x and x.lower() != "times new roman"})
        if sai:
            them("PHONG_CHU", vt, "Phông khác Times New Roman: " + ", ".join(sai), "I.4")
    toan_van = "\n".join(p.text for _, p in cac_doan)
    gon = " ".join(toan_van.split()).replace("–", "-").replace("HOÀ", "HÒA")
    for ma, can, nhan, muc in [("QUOC_HIEU", "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", "quốc hiệu", "II.1"),
                               ("TIEU_NGU", "Độc lập - Tự do - Hạnh phúc", "tiêu ngữ", "II.1"),
                               ("SO_KY_HIEU", "Số:", "số, ký hiệu", "II.3"),
                               ("NOI_NHAN", "Nơi nhận:", "nơi nhận", "II.9")]:
        if can not in gon:
            them(ma, "Toàn văn (thiếu thành phần)", f"Không tìm thấy {nhan}.", muc)
    if not re.search(r"ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}", toan_van):
        them("NGAY_THANG", "Toàn văn (thiếu thành phần)", "Không tìm thấy ngày … tháng … năm ….", "II.4")
    if not any(ten in toan_van for ten, _ in MAU.values()):
        them("TEN_LOAI", "Toàn văn (thiếu thành phần)", "Không tìm thấy tên loại thuộc 4 mẫu hỗ trợ.", "II.5")
    return {"so_loi": len(loi), "dat": not loi, "loi": loi,
            "pham_vi": "Tự động 12 mã: khổ giấy, 4 lề, phông, quốc hiệu, tiêu ngữ, số ký hiệu, ngày tháng, tên loại, nơi nhận.",
            "can_kiem_bang_mat": "Cỡ/kiểu chữ từng thành phần, vị trí, trích yếu, thẩm quyền ký, nội dung. "
                                 "Không xác nhận tuân thủ toàn bộ NĐ30; văn bản scan/hộp chữ cần kiểm trực quan."}
