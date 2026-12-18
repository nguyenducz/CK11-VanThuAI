"""Sinh dữ liệu mô phỏng TÁI LẬP ĐƯỢC cho CK11 (mô tả trong docs/data_card.md).

- data/nguoi_dung.csv : 5 người dùng giả lập, mỗi người một vai trò.
- data/mau_docx/VB001–VB040.docx : 40 văn bản mẫu dựng bằng app.soan_thao.dung_docx (đúng thể thức),
  rồi CÀI LỖI CÓ NHÃN vào 25 văn bản (1–2 lỗi mỗi văn bản, gồm cả ca sát ranh giới).
  15 văn bản sạch có lề thay đổi trong khoảng hợp lệ, gồm đúng ranh giới 30/35 mm (bẫy báo nhầm).
- data/nhan_mau.csv : nhãn lỗi mong đợi của từng văn bản + tách tập phat_trien / kiem_tra.
Nguyên tắc: cố định SEED; không dùng dữ liệu cá nhân thật; nội dung hoàn toàn mô phỏng.
"""
import csv
import random
import zipfile
from io import BytesIO

from docx import Document
from docx.shared import Mm

import _goc  # noqa: F401
from app import config
from app.soan_thao import MAU, dung_docx

SEED = 2026
CHU_DE = ["tập huấn nghiệp vụ văn thư", "tổ chức tuần lễ đọc sách", "khảo sát ý kiến người học",
          "bảo trì phòng máy thực hành", "sinh hoạt chuyên môn tháng 12", "rà soát hồ sơ lưu trữ",
          "tập huấn an toàn thông tin", "kiểm kê tài sản cuối năm"]
LOI = ["LE_TRAI", "PHONG_CHU", "NOI_NHAN", "QUOC_HIEU", "NGAY_THANG", "LE_TREN", "KHO_GIAY", "SO_KY_HIEU",
       "TIEU_NGU", "LE_PHAI"]
NGUOI = [("CB01", "Người soạn A (mô phỏng)", "soan"), ("CB02", "Người soạn B (mô phỏng)", "soan"),
         ("KS01", "Người kiểm soát (mô phỏng)", "kiem_soat"), ("LD01", "Lãnh đạo (mô phỏng)", "lanh_dao"),
         ("VT01", "Văn thư (mô phỏng)", "van_thu")]


def cai_loi(d, ma, r):
    s = d.sections[0]
    if ma == "LE_TRAI":
        s.left_margin = Mm(r.choice([25, 28, 29.5]))           # 29,5 mm: sát ranh giới 30
    elif ma == "LE_TREN":
        s.top_margin = Mm(r.choice([15, 19.5, 26]))
    elif ma == "LE_PHAI":
        s.right_margin = Mm(r.choice([10, 21]))
    elif ma == "KHO_GIAY":
        s.page_width, s.page_height = Mm(215.9), Mm(279.4)     # Letter
    elif ma == "PHONG_CHU":
        if r.random() < 0.5:
            d.styles["Normal"].font.name = "Arial"               # lỗi kế thừa từ style
        else:
            d.paragraphs[-3].runs[0].font.name = "Calibri"       # lỗi ở một đoạn
    for p in d.paragraphs + [p for o in d.tables[0]._cells for p in o.paragraphs]:
        if ma == "NOI_NHAN" and p.text.startswith("Nơi nhận:"):
            p.text = "Gửi:"
        elif ma == "QUOC_HIEU" and "CỘNG HÒA" in p.text:
            p.text = "Độc lập - Tự do - Hạnh phúc"
        elif ma == "TIEU_NGU" and "Độc lập" in p.text:
            p.text = "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"
        elif ma == "NGAY_THANG" and ", ngày " in p.text:
            p.text = "Hà Nội, tháng 12/2026"
        elif ma == "SO_KY_HIEU" and p.text.startswith("Số:"):
            p.text = "…/" + p.text.split("/", 1)[1]


def on_dinh(raw: bytes) -> bytes:
    """Ghi lại zip với thứ tự và thời gian cố định để mỗi lần sinh ra byte giống nhau."""
    ra = BytesIO()
    with zipfile.ZipFile(BytesIO(raw)) as z, zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as w:
        for ten in sorted(z.namelist()):
            w.writestr(zipfile.ZipInfo(ten, (2026, 12, 1, 0, 0, 0)), z.read(ten), zipfile.ZIP_DEFLATED)
    return ra.getvalue()


def main():
    r = random.Random(SEED)
    with open(config.DATA / "nguoi_dung.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["ma", "ho_ten", "vai_tro"]); w.writerows(NGUOI)
    thu_muc = config.DATA / "mau_docx"
    thu_muc.mkdir(exist_ok=True)
    nhan = []
    for i in range(40):
        loai = list(MAU)[i % 4]
        vb = {"loai": loai, "trich_yeu": "Về việc " + r.choice(CHU_DE), "noi_nhan": "Các đơn vị trực thuộc",
              "chuc_vu_ky": "Hiệu trưởng", "dia_danh": "Hà Nội", "ngay": f"2026-{r.choice([1, 2, 11, 12]):02d}-{r.randint(1, 28):02d}",
              "cac_y": ["Các đơn vị tổ chức thực hiện theo kế hoạch đã được phê duyệt.",
                        "Văn phòng tổng hợp kết quả, báo cáo trước ngày 25 hằng tháng."]}
        d = Document(BytesIO(dung_docx(vb)))
        loi = []
        if i < 25:
            loi = [LOI[i % 10]] + ([LOI[(i + 3) % 10]] if i % 3 == 0 else [])
            for ma in loi:
                cai_loi(d, ma, r)
        else:                                                    # văn bản sạch: lề hợp lệ, có ca đúng ranh giới
            d.sections[0].left_margin = Mm(r.choice([30, 32, 35]))
            d.sections[0].top_margin = Mm(r.choice([20, 22.5, 25]))
        b = BytesIO(); d.save(b)
        ten = f"VB{i + 1:03d}.docx"
        (thu_muc / ten).write_bytes(on_dinh(b.getvalue()))
        tap = "kiem_tra" if i % 5 == 4 else "phat_trien"
        nhan.append({"tep": ten, "loai": loai, "loi_mong_doi": ";".join(loi), "tap": tap, "seed": SEED})
    with open(config.DATA / "nhan_mau.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(nhan[0])); w.writeheader(); w.writerows(nhan)
    so_loi = sum(len(x["loi_mong_doi"].split(";")) for x in nhan if x["loi_mong_doi"])
    print(f"Đã sinh {len(nhan)} văn bản · 25 có lỗi ({so_loi} lỗi có nhãn) · 15 sạch · {len(NGUOI)} người dùng · SEED={SEED}")


if __name__ == "__main__":
    main()
