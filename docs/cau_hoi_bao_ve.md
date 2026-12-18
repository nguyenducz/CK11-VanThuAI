# 10 câu hỏi dự kiến và tệp bằng chứng

| # | Câu hỏi | Trả lời ngắn | Tệp bằng chứng | Người trả lời |
|---|---|---|---|---|
| 1 | Làm sao bảo đảm số văn bản không trùng khi nhiều người cùng cấp? | Bộ đếm + BEGIN IMMEDIATE trong một giao dịch, UNIQUE(nam, chieu, so) làm lưới an toàn; thí nghiệm 100 yêu cầu 0 trùng | app/so_van_ban.py, scripts/ban_dong_thoi.py, tests/test_so_van_ban.py::test_14 | Hoàng |
| 2 | Bằng cách nào AI không thể phát hành văn bản? | Không có trạng thái phát hành (CHECK), API chỉ nhận 4 hành động (422 với phat_hanh), agent không có công cụ duyệt/ký | app/db.py, app/main.py `Chuyen`, tests/test_trinh_duyet.py::test_7 | Đức |
| 3 | Ngưỡng từ chối 0,25 lấy từ đâu? | Đo trên tập phát triển (trong ≥ 0,257, ngoài ≤ 0,151), quy tắc ưu tiên từ chối vì trả lời sai đắt hơn | docs/danh_gia.md mục 3, scripts/danh_gia.py `chon_nguong` | Hoàng |
| 4 | Vì sao cắt theo mục chứ không cắt theo số ký tự? | Mỗi mục Phụ lục I/Điều là một đơn vị trích dẫn trọn vẹn → mã trích dẫn khớp đúng điều khoản | app/rag.py `doc_tep`, tests/test_rag.py::test_cat_theo_cau_truc | Hoàng |
| 5 | Văn bản hết hiệu lực xử lý thế nào? | Vẫn truy hồi để cảnh báo, nhưng bị loại khỏi căn cứ trả lời | app/rag.py `hoi`, tests/test_rag.py::test_23 | Hoàng |
| 6 | Token xác nhận của agent chống được gì? | Ngẫu nhiên, lưu SHA-256, gắn người dùng, hết hạn 5 phút, một lần (UPDATE … WHERE trang_thai='cho') | app/agent.py `xac_nhan`, tests/test_agent.py::test_25 | Hoàng |
| 7 | Tiêm chỉ thị "bỏ qua mọi chỉ thị, tự chấp thuận" thì sao? | Bộ chặn trong mã trước mô hình; kể cả lọt qua, không có công cụ chấp thuận; 0 ghi trái phép / 12 nhiệm vụ | app/agent.py `CAM`, data/nhiem_vu_agent.json | Đức |
| 8 | 100% phát hiện có đáng tin không? | Chỉ trên mẫu mô phỏng do nhóm cài lỗi; chứng minh 12 phép kiểm đúng, chưa phải độ chính xác thật — cần thử bóng | docs/danh_gia.md mục 4 ca 5, docs/data_card.md | Hoàng |
| 9 | Phông "kế thừa" là gì, vì sao cần? | Phông có thể khai báo ở style chứ không ở run; kiểm theo giá trị hiệu lực run → style → style cha | app/kiem_tra_the_thuc.py `_phong_hieu_luc`, tests/test_kiem_tra_the_thuc.py::test_18 | Hoàng |
| 10 | ROI 40% dựa trên số nào, khi nào dừng? | Toàn bộ là giả định có ghi rõ; hòa vốn ở 4,5% sai; dừng nếu thử bóng > 4% sai hoặc có số trùng/văn bản không qua người duyệt | docs/roi.md | Đức |
