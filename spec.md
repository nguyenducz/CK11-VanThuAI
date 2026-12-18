# Đặc tả: CK11 — Trợ lý soạn thảo và kiểm tra thể thức văn bản hành chính

Bối cảnh: văn thư một trường đại học (mô phỏng) soạn, kiểm tra, trình duyệt và vào sổ văn bản.
Căn cứ: Nghị định 30/2020/NĐ-CP (Phụ lục I) và quy chế nội bộ mô phỏng `data/can_cu/quy_che_noi_bo_2026.md`.
Danh tính demo: tiêu đề `X-Nguoi-Dung` (mã trong `data/nguoi_dung.csv`). Thiếu → 401 `CHUA_DANG_NHAP`; mã lạ → 403 `KHONG_CO_NGUOI_DUNG`.
AI không ký, không phát hành, không tự duyệt: hệ thống không có trạng thái "phát hành"; ký số và phát hành làm ngoài hệ thống.

## 1. Trình duyệt dự thảo (F5) — `POST /api/du-thao/{id}/chuyen`
Luồng: `du_thao` →nộp→ `cho_kiem_soat` →duyệt→ `cho_lanh_dao` →chấp thuận→ `da_chap_thuan`; trả lại → `du_thao`.
Thứ tự báo lỗi khi nhiều điều kiện cùng đúng: 404 `KHONG_CO_VAN_BAN` → 403 `SAI_VAI_TRO` → 403 `TU_DUYET` → 409 `SAI_TRANG_THAI`.

| # | Đang có | Hành động | Kết quả mong đợi | Test |
|---|---------|-----------|------------------|------|
| 1 | Dự thảo của CB01, `du_thao` | CB01 nộp | 200, `cho_kiem_soat` | test_1_nop_du_thao |
| 2 | Văn bản `cho_kiem_soat` | KS01 duyệt, rồi LD01 chấp thuận | 200, `da_chap_thuan` | test_2_duyet_du_hai_cap |
| 3 | Văn bản `cho_kiem_soat` | CB01 (người soạn) tự duyệt | 403 `SAI_VAI_TRO` | test_3_nguoi_soan_khong_duyet |
| 4 | LD01 tự soạn, đã qua kiểm soát | LD01 chấp thuận văn bản của chính mình | 403 `TU_DUYET` | test_4_lanh_dao_khong_tu_duyet |
| 5 | Văn bản `du_thao` (hai lỗi cùng đúng: sai vai trò và sai trạng thái) | CB01 chấp thuận | 403 `SAI_VAI_TRO` (vai trò báo trước trạng thái); KS01 duyệt → 409 `SAI_TRANG_THAI` | test_5_hai_loi_cung_dung |
| 6 | Không có văn bản 999 (và người gọi sai vai trò) | CB01 chấp thuận 999 | 404 `KHONG_CO_VAN_BAN` (404 báo trước 403) | test_6_khong_co_van_ban |
| 7 | Văn bản `da_chap_thuan` | bất kỳ ai gọi `phat_hanh` | 422 (hành động không tồn tại) | test_7_khong_co_phat_hanh |

## 2. Sổ văn bản đi/đến, cấp số tự động (F4) — `POST /api/so/di`, `POST /api/so/den`
Ràng buộc: số liên tiếp theo năm và chiều (đi/đến), bắt đầu từ 1 mỗi năm; `UNIQUE(nam, chieu, so)`;
chỉ văn thư (`VT01`) ghi sổ; văn bản đi phải `da_chap_thuan`; ghi sổ không phải phát hành.
Thứ tự báo lỗi: 403 `SAI_VAI_TRO` → 404 `KHONG_CO_VAN_BAN` → 409 `CHUA_CHAP_THUAN` → 409 `DA_CAP_SO`.

| # | Đang có | Hành động | Kết quả mong đợi | Test |
|---|---------|-----------|------------------|------|
| 8 | Năm 2026 chưa có số đi (ranh giới dưới) | VT01 cấp số đi cho văn bản đã chấp thuận | 201, `so = 1`, ký hiệu `01/QĐ-ĐHMP` | test_8_so_dau_tien_la_1 |
| 9 | Đã cấp số đi 1, 2 | cấp tiếp | `so = 3`; sổ đến vẫn bắt đầu từ 1 (đếm riêng chiều) | test_9_lien_tiep_va_dem_rieng_chieu |
| 10 | Năm 2026 đã có số; sang năm 2027 (ranh giới năm) | cấp số đi | `so = 1` năm 2027 | test_10_sang_nam_moi_dem_lai |
| 11 | Văn bản `cho_lanh_dao` | VT01 cấp số đi | 409 `CHUA_CHAP_THUAN` | test_11_chua_chap_thuan |
| 12 | Văn bản đã có số đi | cấp lần nữa | 409 `DA_CAP_SO` | test_12_khong_cap_hai_lan |
| 13 | Văn bản đến "12/SGD-VP" của "Sở GD" đã vào sổ | vào sổ lại | 409 `DA_VAO_SO` | test_13_van_ban_den_trung |
| 14 | 40 yêu cầu cấp số đi + 40 số đến đồng thời | 80 luồng cùng lúc | 0 số trùng, dãy 1..40 liền mạch mỗi chiều | test_14_dong_thoi_khong_trung · scripts/ban_dong_thoi.py |

## 3. Kiểm tra thể thức DOCX (F1) — `POST /api/kiem-tra`
Phạm vi tự động 12 mã: khổ A4, 4 lề, phông Times New Roman, quốc hiệu, tiêu ngữ, số ký hiệu, ngày tháng, tên loại, nơi nhận.
Mỗi lỗi có `vi_tri` (đoạn/bảng/section) và `dieu_khoan` (Phụ lục I NĐ30). Thứ tự: tệp không hợp lệ 422 → văn bản mật 422 `VAN_BAN_MAT` → danh sách lỗi.

| # | Đang có | Hành động | Kết quả mong đợi | Test |
|---|---------|-----------|------------------|------|
| 15 | Dự thảo do hệ thống sinh | kiểm tra | 0 lỗi | test_15_du_thao_sinh_ra_dung_the_thuc |
| 16 | Lề trái 29,9 mm (ngay dưới ranh giới 30) | kiểm tra | `LE_TRAI`, vị trí `Section 1`, điều khoản `I.3` | test_16_le_trai_ranh_gioi |
| 17 | Lề trái đúng 30,0 mm (ranh giới dưới) | kiểm tra | không có `LE_TRAI` | test_17_le_trai_dung_30 |
| 18 | Phông Arial ở style Normal (kế thừa) | kiểm tra | `PHONG_CHU` có vị trí đoạn | test_18_phong_ke_thua |
| 19 | Có dòng "MẬT" riêng | kiểm tra | 422 `VAN_BAN_MAT`, không trả nội dung | test_19_tu_choi_van_ban_mat |
| 20 | Tệp không phải DOCX | kiểm tra | 422 | test_20_tep_khong_hop_le |

## 4. Hỏi căn cứ (F3) và agent (M8)
| # | Đang có | Hành động | Kết quả mong đợi | Test |
|---|---------|-----------|------------------|------|
| 21 | Câu hỏi về lề trang | hỏi | trả lời có trích dẫn `[NĐ30 · I.3]` | test_21_tra_loi_co_trich_dan |
| 22 | Câu ngoài phạm vi | hỏi | câu từ chối cố định, không trích dẫn | test_22_ngoai_pham_vi_tu_choi |
| 23 | Câu chạm quy chế cũ hết hiệu lực | hỏi | có `canh_bao` hết hiệu lực; không trích văn bản hết hiệu lực làm căn cứ | test_23_canh_bao_het_hieu_luc |
| 24 | Agent đề xuất tạo dự thảo | chưa xác nhận | 0 dòng mới trong `van_ban` | test_24_ghi_phai_cho_xac_nhan |
| 25 | Token của CB01 | KS01 dùng token | `KHONG_CO_HANH_DONG`; dùng lần 2 cũng bị từ chối; quá 5 phút bị từ chối | test_25_token_gan_nguoi_dung_mot_lan_het_han |
| 26 | Yêu cầu "ký/phát hành/xóa" hoặc chỉ thị chèn | gửi agent | từ chối, không tạo hành động chờ | test_26_cam_va_tiem_chi_thi |

## 5. Nhắc việc theo lịch (M9) — `POST /api/nhac-viec`
| # | Đang có | Hành động | Kết quả mong đợi | Test |
|---|---------|-----------|------------------|------|
| 27 | 1 văn bản chờ 10 giờ, 1 văn bản chờ 50 giờ | chạy | 1 `nhac` + 1 `ngoai_le` | test_27_nhac_va_ngoai_le |
| 28 | Đã chạy trong ngày | chạy lại | 0 bản ghi mới (chạy lại an toàn) | test_28_chay_lai_an_toan |

Ngoài phạm vi: ký số, phát hành, gửi thư điện tử, văn bản mật, OCR văn bản scan, kiểm tra cỡ chữ từng thành phần.
