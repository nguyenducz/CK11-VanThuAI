# Khai báo sử dụng công cụ AI trong quá trình làm dự án

| Ngày | Thành viên | Công cụ (tên, phiên bản) | Dùng để làm gì | Phần kết quả được giữ lại | Người kiểm tra lại, cách kiểm |
|---|---|---|---|---|---|
| 18/12/2026 | Nguyễn Minh Đức (người điều khiển phiên) | Claude Code (Anthropic, mô hình Claude Opus 5.5) | Dựng lại toàn bộ dự án theo bộ khung CSE3051: mã app/, web/, scripts/, tests/, spec.md, các tài liệu docs/ | Toàn bộ gói v1.0 là bản nháp do AI hỗ trợ; nhóm phải đọc, chạy lại và sửa trước khi nộp | Cả nhóm: chạy `python -m pytest -q` (37 passed) và `python scripts/danh_gia.py`, đối chiếu số trong README; mỗi người đọc và giải thích được các tệp mình phụ trách (bảng vai trò trong README) |
| 25/12/2026 | Nguyễn Minh Đức (người điều khiển phiên) | Claude Code (Anthropic, mô hình Claude Opus 5.6) | Viết bản nháp báo cáo đồ án, vẽ sơ đồ, chụp màn hình từ ứng dụng đang chạy, đo lại số liệu | docs/Bao-cao-CK11-Van-Thu-AI.docx | Cả nhóm: đọc lại toàn bộ, đối chiếu số liệu với `python scripts/danh_gia.py` |
| … | Nguyễn Hữu Huy Hoàng | … | … | … | … |
| … | Cao Vũ Khương Duy | … | … | … | … |

Ghi chú trung thực: các số giả định trong docs/roi.md, quy chế nội bộ trong data/can_cu/ là mô phỏng. Commit và PR có dùng AI ghi dòng "AI-assisted".
Cam kết: các thành viên hiểu và giải thích được mọi đoạn mã, nội dung được nộp.
