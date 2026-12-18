# Kiến trúc hệ thống

## Sơ đồ thành phần (Mermaid — GitHub tự vẽ)
```mermaid
flowchart LR
  ND([Người soạn / kiểm soát / lãnh đạo / văn thư]) --> UI[web/ index.html + app.js]
  UI -- HTTP/JSON, X-Nguoi-Dung --> API[app/main.py FastAPI]
  API --> F1[kiem_tra_the_thuc + bao_mat]
  API --> F2[soan_thao]
  API --> F45[trinh_duyet · so_van_ban]
  API --> F3[rag]
  API --> AG[agent: cổng xác nhận]
  API --> NV[nhac_viec]
  AG --> F3 & F45
  F45 & AG & NV --> DB[(SQLite WAL: out/app.db)]
  F3 --> KB[/data/can_cu/*.md/]
  F2 & F3 & AG -. nếu có .-> OL[Ollama qwen2.5:3b]
```

## Luồng chính (sequenceDiagram) — mỗi mũi tên khớp một dòng mã
```mermaid
sequenceDiagram
  participant S as Người soạn CB01
  participant A as API
  participant K as Kiểm soát KS01
  participant L as Lãnh đạo LD01
  participant V as Văn thư VT01
  S->>A: POST /api/du-thao (main.tao_du_thao → soan_thao.dien_dat → trinh_duyet.tao)
  S->>A: POST /api/du-thao/{id}/chuyen nop (trinh_duyet.chuyen)
  K->>A: chuyen duyet (kiểm vai trò, cấm tự duyệt, UPDATE … WHERE trang_thai cũ)
  L->>A: chuyen chap_thuan → da_chap_thuan
  V->>A: POST /api/so/di (so_van_ban.cap_so_di: BEGIN IMMEDIATE → bo_dem +1 → INSERT so_van_ban)
  A-->>V: 201 {"ky_hieu": "01/QĐ-ĐHMP"}; ký và phát hành làm NGOÀI hệ thống
```

## Danh mục API (phương thức, đường dẫn, chức năng, mã trả về)
| Phương thức | Đường dẫn | Chức năng | Mã trả về |
|---|---|---|---|
| GET | /api/suc-khoe | Sống + chế độ LLM | 200 |
| GET | /api/nguoi-dung | Người dùng demo | 200 |
| POST | /api/kiem-tra | F1 kiểm tệp .docx (multipart `tep`) | 200 · 401 · 413 · 422 TEP_KHONG_HOP_LE/VAN_BAN_MAT |
| POST | /api/du-thao | F2 tạo dự thảo | 201 · 401 · 403 · 422 |
| GET | /api/du-thao, /api/du-thao/{id}, /api/du-thao/{id}/docx | Danh sách, chi tiết, tải .docx | 200 · 404 |
| POST | /api/du-thao/{id}/chuyen | F5 nop/duyet/chap_thuan/tra_lai | 200 · 403 SAI_VAI_TRO/TU_DUYET · 404 · 409 SAI_TRANG_THAI · 422 |
| POST | /api/so/di · /api/so/den | F4 cấp số đi, vào sổ đến | 201 · 403 · 404 · 409 CHUA_CHAP_THUAN/DA_CAP_SO/DA_VAO_SO |
| GET | /api/so?nam=&chieu= | Xem sổ | 200 |
| POST | /api/hoi | F3 hỏi căn cứ | 200 · 422 |
| POST | /api/agent · /api/agent/xac-nhan | M8 trợ lý, xác nhận token | 200 · 401 · 422 |
| POST | /api/nhac-viec | M9 chạy nhắc việc (văn thư) | 200 · 403 |
| GET | /api/nhat-ky | 100 dòng nhật ký mới nhất | 200 |

## Lược đồ dữ liệu và ràng buộc (UNIQUE, PRIMARY KEY, CHECK) — app/db.py
| Bảng | Khóa / ràng buộc chính |
|---|---|
| nguoi_dung(ma, ho_ten, vai_tro) | PK ma; CHECK vai_tro ∈ {soan, kiem_soat, lanh_dao, van_thu} |
| van_ban(id, loai, trich_yeu, noi_dung, trang_thai, nguoi_soan, …) | PK id; CHECK loai ∈ 4 mẫu; CHECK trang_thai ∈ 4 trạng thái (không có "phát hành"); FK nguoi_soan |
| bo_dem(nam, chieu, gia_tri) | PK (nam, chieu); CHECK gia_tri > 0 |
| so_van_ban(nam, chieu, so, van_ban_id, co_quan_gui, so_ky_hieu_goc, …) | UNIQUE (nam, chieu, so) · UNIQUE (van_ban_id, chieu) · UNIQUE (co_quan_gui, so_ky_hieu_goc) |
| hanh_dong_cho(id = SHA-256 token, nguoi_dung, cong_cu, tham_so, het_han, trang_thai) | PK id; CHECK trang_thai ∈ {cho, da_lam, tu_choi} |
| nhac_viec(khoa, van_ban_id, loai, …) | UNIQUE khoa = "id:trạng thái:ngày" (chạy lại an toàn) |
| nhat_ky(luc, nguoi, hanh_dong, doi_tuong, chi_tiet) | Trigger chặn UPDATE và DELETE (chỉ ghi thêm) |

## Quyết định kiến trúc (ADR): bối cảnh → lựa chọn → lý do → hệ quả
1. Cấp số: bộ đếm + BEGIN IMMEDIATE thay cho `MAX(so)+1` → không có khe đọc-rồi-ghi; UNIQUE làm lưới an toàn → bản sai có chủ đích mất 98/100 yêu cầu, bản đúng 0.
2. Không có trạng thái/công cụ "phát hành" → yêu cầu "AI không phát hành" được bảo đảm bằng CHECK trong CSDL, không chỉ bằng câu lệnh.
3. Truy hồi TF-IDF ở cả hai chế độ → điểm số tái lập được trên CI, ngưỡng đo một lần; LLM chỉ dùng để diễn đạt câu trả lời và bị kiểm lớp 2 (phải trích đúng mã đã đưa vào).
4. Token xác nhận chỉ lưu SHA-256, gắn người dùng, hết hạn 5 phút, dùng một lần bằng `UPDATE … WHERE trang_thai='cho'` → lộ CSDL không lộ token; hai lần bấm chỉ một lần chạy.
5. Vị trí lỗi theo cấu trúc OOXML (section/đoạn/bảng-hàng-ô) thay vì số trang → không đoán số trang (phụ thuộc phần mềm hiển thị).
