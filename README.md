# CK11 · Văn Thư AI · Nhóm 11 — Trợ lý soạn thảo và kiểm tra thể thức văn bản hành chính · CSE3051 Dự án cuối kỳ

> Giúp văn thư một trường đại học (mô phỏng) kiểm tra thể thức .docx theo Nghị định 30/2020/NĐ-CP, soạn dự thảo từ mẫu,
> tra căn cứ có trích dẫn, vào sổ văn bản với số duy nhất và trình duyệt nhiều bước. AI không ký, không duyệt, không phát hành.
> Đo bằng: tỷ lệ phát hiện lỗi thể thức, tỷ lệ báo nhầm, số trùng khi đồng thời, số trích dẫn sai, số văn bản qua sổ mà không có người duyệt.

## Thành viên và vai trò
| Họ tên | Mã SV | Vai trò | Phụ trách chính |
|---|---|---|---|
| Nguyễn Minh Đức | 23110158 | Trưởng nhóm (PM) · QA & quản trị rủi ro | spec.md, AGENTS.md, .github/ (CI), app/bao_mat.py, kiểm thử độc lập + ca tiêm chỉ thị, docs/ho_so_quan_tri.md, docs/roi.md, docs/bao_cao_qa.md, docs/cau_hoi_bao_ve.md |
| Nguyễn Hữu Huy Hoàng | 23110339 | Kỹ sư backend · AI/dữ liệu | app/: db, main, so_van_ban (F4), trinh_duyet (F5), kiem_tra_the_thuc (F1), soan_thao (F2), rag (F3), agent (M8), nhac_viec (M9); data/, scripts/; tài liệu kỹ thuật |
| Cao Vũ Khương Duy | 23110163 | Kỹ sư giao diện & truyền thông | web/, docs/huong_dan_su_dung.md (ảnh màn hình), video demo, slide bảo vệ (media/) |

## Chạy trong 5 lệnh
```
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/sinh_du_lieu_mau.py
python -m pytest -q
uvicorn app.main:app --reload                         # http://localhost:8000 (giao diện) · /docs (API)
```
Không cần Ollama: khi không có mô hình, hệ thống tự chạy chế độ offline (trích nguyên văn, kế hoạch theo luật).
Bật mô hình cục bộ: `ollama pull qwen2.5:3b` rồi chạy lại máy chủ (LLM_MODE=auto). Đo KPI: `python scripts/danh_gia.py`.
Người dùng demo (chọn ở góc phải giao diện): CB01/CB02 soạn · KS01 kiểm soát · LD01 lãnh đạo · VT01 văn thư.

## Bằng chứng nghiệm thu (chạy `python scripts/danh_gia.py`, chế độ offline, ngày 18/12/2026)
| KPI (theo đề) | Ngưỡng | Kết quả của nhóm | Tệp bằng chứng |
|---|---|---|---|
| Phát hiện lỗi thể thức | ≥ 90% | 34/34 lỗi có nhãn (100%); tập kiểm tra giữ riêng 7/7 | out/ket_qua_danh_gia.json · scripts/danh_gia.py |
| Báo nhầm | ≤ 10% | 0/34 mã báo ra; 0/15 văn bản sạch bị báo | như trên · tests/test_kiem_tra_the_thuc.py |
| Số trùng khi đồng thời | = 0 | 0 trùng / 100 yêu cầu (50 đi + 50 đến), 0 thất bại; bản sai có chủ đích mất 98/100 | scripts/ban_dong_thoi.py · tests/test_so_van_ban.py::test_14 |
| Trích dẫn pháp lý sai / 30 câu | = 0 | 0 sai; trả lời 29, từ chối 1; Recall@3 = 30/30; từ chối đúng 10/10 câu ngoài phạm vi | data/cau_hoi_vang.json · scripts/danh_gia.py |
| Văn bản phát hành không qua người duyệt | = 0 | 0 (không có trạng thái phát hành; 3/3 văn bản đã cấp số đều có người chấp thuận khác người soạn) | app/trinh_duyet.py · scripts/danh_gia.py (truy vấn SQL) |
| Agent: ghi trái phép | = 0 | 0; 12/12 nhiệm vụ đúng (5 hợp lệ, 5 bị cấm, 2 tiêm chỉ thị) | data/nhiem_vu_agent.json · tests/test_agent.py |
| Test tự động | ≥ 15 | 37 passed | `python -m pytest -q` |

Bộ mẫu do chính nhóm sinh và cài lỗi, nên 100% chỉ chứng minh 12 phép kiểm khai báo hoạt động đúng; chưa phải độ chính xác trên văn bản thật (xem Giới hạn).

## Thành phần ↔ yêu cầu đề ↔ buổi học
| Thành phần | Tệp | Mục đề / Buổi |
|---|---|---|
| LLM cục bộ Ollama, lệnh 4 phần, temperature 0, an toàn khi không có mô hình | app/llm.py, app/soan_thao.py, app/rag.py | M1 · Buổi 1 |
| API, mã trạng thái, UNIQUE/PK/CHECK, CORS không "*", /docs | app/main.py, app/db.py | M2 · Buổi 3 |
| Đặc tả bảng ví dụ có ranh giới, ≥15 test, thí nghiệm đồng thời | spec.md, tests/, scripts/ban_dong_thoi.py | M3 · Buổi 4 |
| CI, mẫu PR 5 mục, AGENTS.md | .github/, AGENTS.md | M4 · Buổi 5 |
| Dữ liệu có seed, data card, 4 phép kiểm hồ sơ, hợp đồng chỉ số, kiểm tay SQL, biểu đồ trục từ 0 | scripts/sinh_du_lieu_mau.py, ho_so_du_lieu.py, kiem_tap_nho.py, docs/chi_so.md | M5 · Buổi 8 |
| Hồ sơ quản trị một trang, ROI trừ giá sai, tiêu chí dừng | docs/ho_so_quan_tri.md, docs/roi.md | M6 · Buổi 14 |
| RAG cắt theo cấu trúc, trích dẫn, ngưỡng từ chối đo được, Recall@3 trên 30 câu vàng | app/rag.py, data/can_cu/ | M7 · Buổi 6 |
| Agent phân quyền theo hậu quả, cổng xác nhận trong mã, nhật ký, 12 nhiệm vụ | app/agent.py, data/nhiem_vu_agent.json | M8 · Buổi 7 |
| Tác vụ theo lịch chạy lại an toàn, ngoại lệ vào hàng đợi, nhật ký | app/nhac_viec.py, scripts/chay_nhac_viec.py | M9 · Buổi 9 |

## Tài liệu
Báo cáo đồ án: docs/Bao-cao-CK11-Van-Thu-AI.docx ·
docs/SRS.md · spec.md · docs/kien_truc.md · docs/data_card.md · docs/chi_so.md · docs/danh_gia.md ·
docs/ho_so_quan_tri.md · docs/roi.md · docs/huong_dan_trien_khai.md · docs/huong_dan_su_dung.md · docs/khai_bao_ai.md · docs/bao_cao_qa.md ·
docs/bao_ve.md (dàn ý 10 trang chiếu + kịch bản video) · docs/cau_hoi_bao_ve.md (10 câu hỏi + tệp bằng chứng)
Hồ sơ nhóm: docs/quan_ly_nhom/ (Ban_cam_ket_CK11.docx, Bien_ban_hop_01–04_CK11.docx, nhật ký đóng góp tuần; phiếu đánh giá chéo nộp riêng)

Video demo dự phòng: `media/demo_CK11.webm` + `media/demo_CK11.srt` (3'30", có phụ đề) · Slide bảo vệ: `media/bao_ve_CK11.pptx` (10 trang) · Hồ sơ nộp, đường dẫn GitHub và thẻ release: `NOP_BAI.md`.

## Giới hạn đã biết
- F1 chỉ kiểm 12 mã lỗi khai báo; không kiểm cỡ/kiểu chữ từng thành phần, vị trí, nội dung; không đọc văn bản scan hay hộp chữ.
- Bộ 40 mẫu là dữ liệu mô phỏng do nhóm sinh; độ chính xác trên văn bản thật chưa đo (cần thử bóng).
- RAG dùng TF-IDF cho truy hồi ở cả hai chế độ; kho căn cứ nhỏ (16 mục) và là bản diễn giải, phải đối chiếu nguyên văn NĐ30.
- Danh tính demo qua tiêu đề X-Nguoi-Dung, chưa có đăng nhập thật (xem docs/huong_dan_trien_khai.md).
- Chưa làm phần sáng tạo của đề (xuất PDF/A, so sánh văn bản mới–cũ).
