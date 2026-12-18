"""Cấu hình đọc từ biến môi trường (.env). Không ghi bí mật trong mã nguồn."""
import os
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("DATA_DIR", GOC / "data"))
OUT = Path(os.getenv("OUT_DIR", GOC / "out"))
OUT.mkdir(parents=True, exist_ok=True)
DB_PATH = os.getenv("DB_PATH", str(OUT / "app.db"))

LLM_MODE = os.getenv("LLM_MODE", "auto")            # auto | ollama | offline
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MO_HINH_SINH = os.getenv("MO_HINH_SINH", "qwen2.5:3b")
ALLOWED_ORIGINS = [o for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",") if o]

# Nghiệp vụ CK11
CO_QUAN = os.getenv("CO_QUAN", "TRƯỜNG ĐẠI HỌC MÔ PHỎNG")
VIET_TAT = os.getenv("VIET_TAT", "ĐHMP")
NGUONG_RAG = float(os.getenv("NGUONG_RAG", "0.25"))   # chọn bằng scripts/danh_gia.py trên tập phát triển (quy tắc trong docs/danh_gia.md)
TOP_K = 3
SO_VONG_AGENT = 4
HAN_XAC_NHAN_GIAY = 300                               # hành động chờ của agent hết hạn sau 5 phút
NGUONG_QUA_HAN_GIO = 48                               # nhắc việc: chờ quá 48 giờ → hàng ngoại lệ
THOI_DIEM = os.getenv("THOI_DIEM", "")                # cố định "bây giờ" khi kiểm thử
