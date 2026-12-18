# Đặc tả yêu cầu phần mềm (rút gọn) — CK11 · Văn Thư AI

## 1. Vấn đề và mục tiêu
- Vấn đề: văn thư kiểm thể thức bằng mắt theo Phụ lục I NĐ 30/2020/NĐ-CP; lỗi lề, phông, thiếu quốc hiệu/nơi nhận
  thường chỉ phát hiện khi trình ký, phải in lại. Sổ văn bản ghi tay/Excel dễ trùng số khi nhiều người cùng ghi.
  [MÔ PHỎNG] Nhóm giả định 400 văn bản/tháng, 10 phút kiểm thể thức thủ công/văn bản (cần khảo sát lại khi triển khai).
- Mục tiêu đo được: phát hiện lỗi ≥ 90%, báo nhầm ≤ 10% (scripts/danh_gia.py trên 40 mẫu có nhãn);
  0 số trùng khi đồng thời (scripts/ban_dong_thoi.py); 0 trích dẫn sai trên 30 câu (data/cau_hoi_vang.json);
  0 văn bản vào sổ đi mà không có người duyệt (truy vấn SQL trong scripts/danh_gia.py).

## 2. Người dùng và bên liên quan
| Vai trò | Nhu cầu | Quyền trong hệ thống |
|---|---|---|
| Người soạn (CB01, CB02) | Soạn nhanh đúng mẫu, biết lỗi ở đâu | Kiểm tra, tạo dự thảo, nộp dự thảo của mình, dùng trợ lý |
| Người kiểm soát (KS01) | Duyệt nội dung, thể thức | Duyệt / trả lại ở bước kiểm soát |
| Lãnh đạo (LD01) | Chấp thuận văn bản đúng | Chấp thuận / trả lại; không tự chấp thuận văn bản mình soạn |
| Văn thư (VT01) | Sổ đi/đến không trùng số, nhắc việc | Cấp số đi, vào sổ đến, chạy nhắc việc; không soạn |
| Người nhận văn bản | Văn bản đúng thể thức, đúng thẩm quyền | Không dùng hệ thống |

## 3. Yêu cầu chức năng
| Mã | Mô tả | Ưu tiên | Tiêu chí nghiệm thu | Buổi kiến thức |
|---|---|---|---|---|
| F1 | Kiểm tra thể thức .docx, báo từng lỗi kèm vị trí và điều khoản | Phải | ≥ 90% phát hiện, ≤ 10% báo nhầm; spec.md dòng 15–20 | 3, 8 |
| F2 | Soạn dự thảo từ 4 mẫu, nhãn "dự thảo do AI hỗ trợ" | Phải | Dự thảo sinh ra qua F1 với 0 lỗi (test_15) | 1 |
| F3 | Hỏi căn cứ có trích dẫn, cảnh báo văn bản hết hiệu lực | Phải | 0 trích dẫn sai / 30; Recall@3 ≥ 27/30; spec 21–23 | 1, 6 |
| F4 | Sổ đi/đến, cấp số tự động duy nhất | Phải | 0 trùng khi đồng thời; spec 8–14 | 3, 4 |
| F5 | Trình duyệt nhiều bước, không tự phát hành | Phải | 0 văn bản qua sổ không có người duyệt; spec 1–7 | 4, 14 |
| M8 | Trợ lý agent có cổng xác nhận | Phải | 0 ghi trái phép trên 12 nhiệm vụ; spec 24–26 | 7 |
| M9 | Nhắc việc theo lịch, chạy lại an toàn | Nên | Chạy lại 0 bản ghi mới; spec 27–28 | 9 |
| S1 | Xuất PDF/A, so sánh văn bản mới–cũ | Có thể | Chưa làm | — |

## 4. Yêu cầu phi chức năng
| Mã | Loại | Yêu cầu đo được |
|---|---|---|
| N1 | An toàn | Tệp > 5 MiB → 413; zip bom (>25 MiB giải nén, >2000 mục) hoặc có macro → 422 |
| N2 | Riêng tư | Tệp tải lên chỉ xử lý trong bộ nhớ, không ghi đĩa; văn bản có dấu "MẬT" → 422, không trả nội dung |
| N3 | Khả dụng | Toàn bộ test chạy không cần Ollama (LLM_MODE=offline) |
| N4 | Truy vết | Mọi thao tác ghi có dòng trong `nhat_ky`; trigger chặn UPDATE/DELETE nhật ký |
| N5 | Hiệu năng | 100 yêu cầu ghi sổ đồng thời hoàn tất không lỗi (scripts/ban_dong_thoi.py) |

## 5. Phạm vi và ngoài phạm vi
Trong phạm vi: F1–F5, M8, M9 trên dữ liệu mô phỏng. Ngoài phạm vi: ký số, phát hành, gửi thư, văn bản mật, OCR, kiểm cỡ chữ từng thành phần.

## 6. Giả định, ràng buộc, rủi ro
- Giả định: đơn vị dùng .docx; quy chế nội bộ trong data/can_cu là MÔ PHỎNG.
- Ràng buộc: chạy được trên máy sinh viên không GPU; không dữ liệu thật trong kho mã.
- Rủi ro: người dùng tin "0 lỗi" là đúng toàn bộ NĐ30 → giao diện luôn ghi phạm vi và mục "cần kiểm bằng mắt".
