# Thẻ dữ liệu (Data card)

| Mục | Nội dung |
|---|---|
| Tên bộ dữ liệu, phiên bản | CK11-VanThu-MoPhong v1.0 (18/12/2026) |
| Nguồn | Mô phỏng: `python scripts/sinh_du_lieu_mau.py`, SEED = 2026, sinh lại cho cùng byte (zip cố định thứ tự, thời gian). Kho căn cứ `data/can_cu/`: bản diễn giải Phụ lục I NĐ 30/2020/NĐ-CP (nguồn công khai datafiles.chinhphu.vn) + 2 quy chế nội bộ MÔ PHỎNG do nhóm viết |
| Kích thước, các bảng, các cột | 40 tệp `data/mau_docx/VB001–VB040.docx` (~1,6 MB, không đưa vào zip/kho mã — sinh lại bằng lệnh trên); `data/nhan_mau.csv` (tep, loai, loi_mong_doi, tap, seed); `data/nguoi_dung.csv` (ma, ho_ten, vai_tro; 5 dòng); `data/can_cu/*.md` (16 mục); `cau_hoi_vang.json` 30 câu; `cau_hoi_ngoai.json` 10 câu; `cau_hoi_phat_trien.json` 10 + 5 câu; `nhiem_vu_agent.json` 12 nhiệm vụ |
| Lỗi/ca đặc biệt cài sẵn và nhãn | 25 văn bản có 1–2 lỗi (34 lỗi có nhãn, 10 mã: KHO_GIAY, LE_TREN, LE_TRAI, LE_PHAI, PHONG_CHU, QUOC_HIEU, TIEU_NGU, SO_KY_HIEU, NGAY_THANG, NOI_NHAN; mỗi mã 3–4 lần); ca sát ranh giới: lề trái 29,5 mm, lề trên 19,5 mm; phông sai ở style kế thừa hoặc ở một đoạn. 15 văn bản sạch có lề đúng ranh giới 30/35 mm, 20/25 mm (bẫy báo nhầm). Kho căn cứ có 1 quy chế HẾT HIỆU LỰC (QC2024) để kiểm cảnh báo |
| Cách chia train/kiểm | Văn bản thứ 5, 10, 15… (`i % 5 == 4`) vào tập `kiem_tra` (8 văn bản, 7 lỗi); còn lại `phat_trien` (32). Câu hỏi: tập phát triển (chọn ngưỡng) tách riêng khỏi 30 câu vàng + 10 câu ngoài phạm vi (chỉ dùng để đo) |
| Dữ liệu cá nhân? Biện pháp ẩn danh | Không có. Tên người dùng là nhãn "(mô phỏng)"; cơ quan "TRƯỜNG ĐẠI HỌC MÔ PHỎNG"; nội dung văn bản chung chung |
| Thời hạn lưu, người được xem | Công khai trong kho mã của nhóm. Khi triển khai: dự thảo 30 ngày, nhật ký 90 ngày (QC2026 Điều 4), chỉ vai trò liên quan xem |
| Hạn chế, thiên lệch đã biết | Mẫu do cùng mã `soan_thao.dung_docx` dựng nên cấu trúc đồng nhất, dễ hơn văn bản thật (bảng lồng, hộp chữ, mẫu của đơn vị khác). Mỗi văn bản chỉ 1–2 lỗi, không có lỗi cỡ chữ/vị trí. Câu hỏi vàng do nhóm viết, gần cách diễn đạt của kho căn cứ → Recall có thể cao hơn khi dùng thật |

Hồ sơ dữ liệu (4 phép kiểm, `python scripts/ho_so_du_lieu.py`): số lượng 40/40, 25 có lỗi · không thiếu giá trị · không trùng (SHA-256) · nhãn thuộc 12 mã hợp lệ, 2 tập đúng tên — cả 4 ĐẠT.
