# Hướng dẫn triển khai

1. **Yêu cầu máy chủ:** 2 vCPU, 4 GB RAM, 5 GB đĩa cho chế độ offline. Bật Ollama với qwen2.5:3b: thêm 4 GB RAM (không cần GPU; có GPU thì nhanh hơn). Python 3.12.
2. **Cài đặt (venv):**
   ```
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env          # sửa CO_QUAN, VIET_TAT, ALLOWED_ORIGINS (tên miền thật, không dùng "*")
   python -m pytest -q
   uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
   ```
   Biến môi trường: LLM_MODE (auto/ollama/offline), OLLAMA_URL, MO_HINH_SINH, ALLOWED_ORIGINS, CO_QUAN, VIET_TAT, NGUONG_RAG, DB_PATH, OUT_DIR.
3. **Nạp dữ liệu thật thay dữ liệu mô phỏng:** `data/nguoi_dung.csv` (cột ma, ho_ten, vai_tro ∈ soan/kiem_soat/lanh_dao/van_thu);
   kho căn cứ `data/can_cu/*.md` — mỗi tệp có dòng `Mã:`, `Hiệu lực: YYYY-MM-DD → YYYY-MM-DD|còn hiệu lực`, `Nguồn:`; mỗi mục bắt đầu
   bằng `## I.3 …` hoặc `## Điều n …`. Không đưa văn bản mật hoặc dữ liệu cá nhân vào kho căn cứ.
   Bộ đếm sổ đầu năm: nếu chuyển từ sổ giấy giữa năm, chèn `bo_dem(nam, chieu, gia_tri)` bằng số cuối của sổ giấy.
4. **Tải mô hình Ollama, đo lại ngưỡng:** `ollama pull qwen2.5:3b`; viết lại `data/cau_hoi_phat_trien.json` theo kho căn cứ thật, chạy
   `python scripts/danh_gia.py`, đặt `NGUONG_RAG` bằng giá trị "gợi ý" in ra; chạy lại với `LLM_MODE=ollama` để đo lớp 2.
5. **Xác thực, HTTPS, sao lưu, lịch:** đặt máy chủ sau reverse proxy (nginx) có SSO của trường; proxy xóa mọi `X-Nguoi-Dung` từ trình duyệt
   và tự điền từ phiên SSO (không cho người dùng tự đặt). HTTPS ở proxy. Sao lưu `out/app.db` mỗi đêm bằng `sqlite3 out/app.db ".backup bak.db"`.
   Nhắc việc: cron `0 7 * * 1-5 cd /srv/ck11 && .venv/bin/python scripts/chay_nhac_viec.py` (chạy lại an toàn).
6. **Theo dõi:** bảng `nhat_ky` (chỉ ghi thêm) và `GET /api/nhat-ky`; chạy `python scripts/danh_gia.py` hằng tuần trên bộ đánh giá cố định;
   cảnh báo khi truy vấn "văn bản vào sổ đi không có người duyệt" > 0 hoặc hàng ngoại lệ nhắc việc tăng liên tục.
