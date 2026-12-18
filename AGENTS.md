# Quy tắc chung cho người và agent trong kho mã này (CK11 · Văn Thư AI)

## Cấu trúc
- app/: máy chủ FastAPI — config, db (lược đồ + ràng buộc), kiem_tra_the_thuc (F1), soan_thao (F2), rag (F3),
  so_van_ban (F4), trinh_duyet (F5), agent (M8), nhac_viec (M9), bao_mat (chặn văn bản mật), llm (Ollama)
- web/: giao diện; data/: dữ liệu mô phỏng (chỉ người phụ trách dữ liệu sửa); scripts/: sinh dữ liệu, đo KPI; tests/; docs/

## Chạy test
python -m pytest -q   (không cần Ollama; LLM_MODE=offline trong tests/conftest.py)

## Không được sửa
- tests/ và spec.md khi đang làm tính năng (chỉ sửa trong PR riêng có người duyệt; test lưu trước phần triển khai)
- .github/ (cổng CI)
- data/ (trừ người phụ trách dữ liệu); không sửa kỳ vọng test để che lỗi

## Xong việc nghĩa là
- pytest xanh trên CI; PR < 200 dòng, một ý, mô tả 5 mục; có test cho hành vi mới; ghi "AI-assisted" nếu có dùng AI
- SQL chỉ dùng tham số ?; không ghi bí mật vào mã; thao tác ghi do AI đề nghị phải qua token xác nhận trong mã
  (gắn người dùng, hết hạn 5 phút, dùng một lần)
- AI không ký, không duyệt, không phát hành; không thêm trạng thái/công cụ "phát hành" hay "ký"
- Không làm giả số đo, kết quả test, tác giả commit hay phiếu đánh giá chéo; mọi số đo có lệnh tái lập (scripts/danh_gia.py)
