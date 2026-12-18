# Đề xuất triển khai và ROI

Mọi số dưới đây là **[GIẢ ĐỊNH]** của nhóm cho một trường ~400 văn bản đi/tháng, chưa khảo sát thực tế; tỷ lệ sai chưa có
thử bóng nên dùng giả định và tính thêm **tỷ lệ sai hòa vốn**. Thay bằng số đo sau 2 tuần thử bóng.

| Khoản | Giá trị | Nguồn số liệu |
|---|---|---|
| Công tiết kiệm mỗi tháng (giờ × đơn giá) | Kiểm thể thức: 400 vb × (10 − 3) phút = 46,7 giờ; soạn từ mẫu: 150 dự thảo × 10 phút = 25 giờ → 71,7 giờ × 60.000 đ = **4.300.000 đ** | [GIẢ ĐỊNH] thời gian thao tác; đơn giá giờ công chuyên viên |
| Chi phí xây dựng, vận hành mỗi tháng | Xây dựng 3 người × 60 giờ × 60.000 đ = 10,8 triệu, khấu hao 12 tháng = 900.000 đ; máy chủ nội bộ 1.000.000 đ; bảo trì 4 giờ × 150.000 đ = 600.000 đ → **2.500.000 đ** | [GIẢ ĐỊNH] |
| Tỷ lệ sai đo từ thử bóng (shadow) | **Chưa đo.** Trên mẫu mô phỏng: bỏ sót 0/34, báo nhầm 0/34. Dùng giả định thận trọng **2%** văn bản có lỗi AI bỏ sót mà người duyệt cũng không thấy | scripts/danh_gia.py; [GIẢ ĐỊNH] 2% |
| Giá trung bình của một câu trả lời/quyết định sai | **100.000 đ** (sửa, in lại, trình ký lại ≈ 1,5 giờ công) | [GIẢ ĐỊNH] |
| ROI đã trừ giá của sai = (lợi ích − chi phí − số lần sai × giá sai) / chi phí | (4.300.000 − 2.500.000 − 400 × 2% × 100.000) / 2.500.000 = (4.300.000 − 2.500.000 − 800.000) / 2.500.000 = **40%/tháng**. Hòa vốn khi số sai = 1.800.000 / 100.000 = 18 vb/tháng, tức **tỷ lệ sai 4,5%** | Tính từ các dòng trên |

Thang triển khai: thử bóng (2 tuần, văn thư vẫn làm tay, hệ thống chạy song song, so kết quả) → hỗ trợ có người duyệt (hiện tại:
mọi văn bản qua kiểm soát + lãnh đạo) → tự động một phần (chỉ F1 báo lỗi tự động khi nộp) → tự động (KHÔNG áp dụng cho ký, duyệt, phát hành).
Điều kiện lên bậc: thử bóng trên ≥ 200 văn bản thật đã ẩn danh, phát hiện ≥ 90%, báo nhầm ≤ 10%, 0 trùng số, 0 trích dẫn sai.

Ba KPI theo dõi cùng lúc: tỷ lệ phát hiện lỗi thể thức · tỷ lệ báo nhầm · số văn bản vào sổ đi không có người duyệt (phải = 0).
Tiêu chí dừng (viết trước khi chạy): dừng và quay về bậc trước nếu **một** trong các điều sau xảy ra: tỷ lệ sai thử bóng > 4%
(dưới mức hòa vốn 4,5%); báo nhầm > 10% hai tuần liền; bất kỳ số trùng nào trong sổ; bất kỳ văn bản nào vào sổ đi mà không có người
chấp thuận; một trích dẫn tới văn bản hết hiệu lực được dùng làm căn cứ.
