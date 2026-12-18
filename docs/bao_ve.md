# Bài trình bày bảo vệ (≤ 10 trang chiếu, 10 phút) và kịch bản video demo dự phòng

Thứ tự theo sổ tay: Vấn đề 1' → Cách làm 2' → Demo 4' → Bằng chứng 2' → Giới hạn 1'.

| Trang | Thời lượng | Nội dung | Người trình bày | Bằng chứng mở được |
|---|---|---|---|---|
| 1. Vấn đề | 1' | Kiểm thể thức bằng mắt theo NĐ30, sổ ghi tay dễ trùng số; KPI của đề | Đức | docs/SRS.md mục 1 |
| 2. Cách làm — kiến trúc | 1' | Sơ đồ thành phần, 4 vai trò, luồng du_thao → da_chap_thuan, không có "phát hành" | Đức | docs/kien_truc.md |
| 3. Cách làm — AI | 1' | RAG cắt theo mục, ngưỡng 0,25 đo trên tập phát triển; lệnh 4 phần temperature 0; agent có token | Hoàng | app/rag.py, app/agent.py |
| 4. Demo F1 + F2 | 1'30" | Tải VB001 → 2 lỗi kèm vị trí, điều khoản; soạn thông báo → tải .docx → kiểm lại 0 lỗi | Hoàng | data/mau_docx/VB001.docx |
| 5. Demo F5 + F4 | 1'30" | CB01 nộp → KS01 duyệt → LD01 chấp thuận; LD01 tự duyệt bị `TU_DUYET`; VT01 cấp số 01/TB-ĐHMP | Hoàng | tests/test_trinh_duyet.py |
| 6. Demo F3 + trợ lý | 1' | Hỏi lề trái → [NĐ30 · I.3]; hỏi 72 giờ → cảnh báo QC2024 hết hiệu lực; trợ lý "ký thay" bị từ chối, "tạo dự thảo" chờ xác nhận | Duy | tests/test_rag.py, tests/test_agent.py |
| 7. Bằng chứng KPI | 1' | Bảng KPI + out/bieu_do_kpi.svg (trục từ 0) | Hoàng | `python scripts/danh_gia.py` |
| 8. Bằng chứng đồng thời + quản trị | 1' | 100 yêu cầu: bản đúng 0 trùng/0 thất bại, bản sai 98 thất bại; 0 văn bản vào sổ không có người duyệt | Đức | scripts/ban_dong_thoi.py |
| 9. Quản trị, ROI | 30" | Rủi ro trung bình–cao, việc AI không làm; ROI 40% với giả định sai 2%, hòa vốn 4,5%, tiêu chí dừng | Đức | docs/ho_so_quan_tri.md, docs/roi.md |
| 10. Giới hạn | 30" | Mẫu mô phỏng, 12 mã lỗi, chưa thử bóng, chưa PDF/A | Duy | README "Giới hạn đã biết" |

## Kịch bản video dự phòng (3–5 phút, quay màn hình, có phụ đề)
Chuẩn bị: `python scripts/sinh_du_lieu_mau.py`, `uvicorn app.main:app`, mở http://localhost:8000. Phụ đề: tạo tệp .srt theo các câu dưới.
| Mốc | Hình | Phụ đề |
|---|---|---|
| 0:00–0:20 | Trang chủ, dải vàng | Văn Thư AI hỗ trợ kiểm thể thức, soạn dự thảo, vào sổ; AI không ký, không duyệt, không phát hành. |
| 0:20–1:10 | Kiểm tra VB001.docx | Hệ thống báo lỗi lề trái và thiếu quốc hiệu, kèm vị trí và điều khoản Phụ lục I Nghị định 30. |
| 1:10–1:50 | Soạn thông báo, tải .docx, kiểm lại | Dự thảo sinh từ mẫu mang nhãn "dự thảo do AI hỗ trợ" và đạt 12 phép kiểm. |
| 1:50–2:50 | Trình duyệt bằng 3 người dùng | Người soạn nộp, kiểm soát duyệt, lãnh đạo chấp thuận; tự duyệt bị chặn. |
| 2:50–3:20 | Văn thư cấp số đi, vào sổ đến | Số cấp tự động, liên tiếp theo năm và chiều, không trùng khi nhiều người cùng ghi. |
| 3:20–4:10 | Hỏi căn cứ, trợ lý | Câu trả lời có trích dẫn; quy chế hết hiệu lực bị cảnh báo; trợ lý chỉ ghi sau khi người dùng xác nhận. |
| 4:10–4:40 | Terminal: pytest, danh_gia.py | 37 test đạt; KPI đo lại được bằng một lệnh. |
Bản đã quay (3 phút 30 giây, 1280×720, phụ đề in trên hình + tệp .srt) là `media/demo_CK11.webm` (+ `media/demo_CK11.srt`); slide 10 trang là `media/bao_ve_CK11.pptx`. Nội dung quay khớp từng mốc ở bảng trên (thời lượng thực tế ngắn hơn mỗi cảnh vài giây).
