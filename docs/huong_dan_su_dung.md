# Hướng dẫn sử dụng (cho người dùng cuối)
Mở http://localhost:8000, chọn người dùng ở góc phải (bản demo; khi triển khai sẽ đăng nhập SSO). Dải vàng nhắc: dữ liệu mô phỏng,
AI không ký, không duyệt, không phát hành, không tải văn bản mật. Ảnh chụp màn hình (chụp từ bản chạy thật khi quay video demo) nằm trong docs/anh/ và ở cuối trang này.

| Chức năng | Mục đích | Các bước | Lỗi thường gặp → cách xử lý |
|---|---|---|---|
| Kiểm tra thể thức | Tìm lỗi lề, khổ giấy, phông, thành phần bắt buộc | Tab *Kiểm tra thể thức* → chọn .docx → *Kiểm tra* → đọc bảng Mã / Vị trí / Mô tả / Điều khoản | `TEP_KHONG_HOP_LE`: tệp không phải .docx hoặc có macro → lưu lại dạng .docx. `VAN_BAN_MAT`: văn bản có dấu mật → xử lý ngoài hệ thống. `TEP_QUA_LON`: > 5 MB |
| Soạn dự thảo | Tạo văn bản đúng mẫu | Tab *Soạn dự thảo* → chọn loại, nhập trích yếu, mỗi dòng một ý, nơi nhận, ngày → *Tạo dự thảo* → *Tải .docx* | 422: trích yếu < 5 ký tự hoặc thiếu ý. Người soạn chịu trách nhiệm nội dung; đọc lại trước khi nộp |
| Trình duyệt | Đưa văn bản qua kiểm soát và lãnh đạo | Tab *Trình duyệt*: người soạn *Nộp* → KS01 *Duyệt* hoặc *Trả lại* → LD01 *Chấp thuận* hoặc *Trả lại* | `SAI_VAI_TRO`: bạn không có quyền bước này. `TU_DUYET`: không duyệt văn bản mình soạn. `SAI_TRANG_THAI`: văn bản không ở bước đó (tải lại danh sách) |
| Sổ văn bản | Cấp số đi, vào sổ đến | VT01: tab *Trình duyệt* → *Cấp số đi* cho văn bản đã chấp thuận; tab *Sổ văn bản* → nhập cơ quan gửi, số ký hiệu gốc, trích yếu → *Vào sổ đến*; *Chạy nhắc việc* | `CHUA_CHAP_THUAN`; `DA_CAP_SO`; `DA_VAO_SO`: văn bản đến đã có trong sổ |
| Hỏi căn cứ | Tra quy định có trích dẫn | Tab *Hỏi căn cứ* → nhập câu hỏi → đọc câu trả lời, mã trích dẫn, cảnh báo ⚠ | Câu từ chối: kho căn cứ không có nội dung → tra văn bản gốc. ⚠ hết hiệu lực: không dùng văn bản đó |
| Trợ lý | Nói bằng lời để tạo/nộp dự thảo | Tab *Trợ lý* → gõ yêu cầu → đọc câu xác nhận → *Đồng ý* / *Từ chối* | `KHONG_CO_HANH_DONG`: mã xác nhận đã dùng, hết hạn 5 phút hoặc của người khác → gửi lại yêu cầu. Yêu cầu ký/duyệt/phát hành/xóa luôn bị từ chối |

## Ảnh chụp màn hình

**Kiểm tra thể thức** — mỗi lỗi có mã, vị trí, mô tả và điều khoản Phụ lục I NĐ30:
![Kiểm tra thể thức](anh/f1_kiem_tra.jpg)

**Soạn dự thảo** — tạo từ mẫu, tải .docx có nhãn "dự thảo do AI hỗ trợ":
![Soạn dự thảo](anh/f2_soan.jpg)

**Trình duyệt và cấp số** — văn thư cấp số đi sau khi lãnh đạo chấp thuận:
![Trình duyệt](anh/f5_duyet.jpg)

**Sổ văn bản** — số đi và số đến đếm riêng, văn bản đến trùng bị chặn:
![Sổ văn bản](anh/f4_so.jpg)

**Hỏi căn cứ** — câu trả lời có trích dẫn; quy chế hết hiệu lực bị cảnh báo:
![Hỏi căn cứ](anh/f3_het_hieu_luc.jpg)

**Trợ lý** — thao tác ghi chỉ chạy khi người dùng bấm Đồng ý:
![Trợ lý](anh/m8_tro_ly.jpg)
