"""CK11 · Văn Thư AI — máy chủ API (FastAPI).

Chạy: uvicorn app.main:app --reload    → giao diện http://localhost:8000 · tài liệu API /docs
"""
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import agent, config, db as csdl, kiem_tra_the_thuc, llm, nhac_viec, rag, so_van_ban, soan_thao, trinh_duyet
from .db import LoiNghiepVu


@asynccontextmanager
async def khoi_dong(_app):
    db = csdl.ket_noi()
    csdl.nap_nguoi_dung(db)
    db.close()
    yield


app = FastAPI(lifespan=khoi_dong, title="CK11 · Văn Thư AI", version="1.0.0",
              description="Kiểm tra thể thức · Soạn dự thảo · Hỏi căn cứ (RAG) · Sổ văn bản · Trình duyệt · Trợ lý (agent)")
app.add_middleware(CORSMiddleware, allow_origins=config.ALLOWED_ORIGINS,  # không dùng "*"
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type", "X-Nguoi-Dung"])


@app.exception_handler(LoiNghiepVu)
async def _loi(_req, e: LoiNghiepVu):
    from fastapi.responses import JSONResponse
    return JSONResponse({"detail": e.chi_tiet}, status_code=e.ma)


def lay_db():
    db = csdl.ket_noi()
    try:
        yield db
    finally:
        db.close()


def nguoi_dung(x_nguoi_dung: str | None = Header(None), db=Depends(lay_db)) -> str:
    """Demo: mã người dùng trong tiêu đề X-Nguoi-Dung. Triển khai thật: SSO điền tiêu đề (docs/huong_dan_trien_khai.md)."""
    if not x_nguoi_dung:
        raise HTTPException(401, "CHUA_DANG_NHAP")
    if not db.execute("SELECT 1 FROM nguoi_dung WHERE ma = ?", (x_nguoi_dung,)).fetchone():
        raise HTTPException(403, "KHONG_CO_NGUOI_DUNG")
    return x_nguoi_dung


class DuThao(BaseModel):
    loai: Literal["quyet_dinh", "thong_bao", "to_trinh", "ke_hoach"]
    trich_yeu: str = Field(..., min_length=5, max_length=200, examples=["Về việc tổ chức tập huấn nghiệp vụ văn thư"])
    cac_y: list[str] = Field(..., min_length=1, max_length=20)
    noi_nhan: str = Field("Các đơn vị trực thuộc", max_length=200)
    chuc_vu_ky: str = Field("Hiệu trưởng", max_length=60)
    dia_danh: str = Field("Hà Nội", max_length=60)
    ngay: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", examples=["2026-12-18"])


class Chuyen(BaseModel):
    hanh_dong: Literal["nop", "duyet", "chap_thuan", "tra_lai"]          # không có "phat_hanh"
    y_kien: str = Field("", max_length=500)


class SoDi(BaseModel):
    van_ban_id: int


class SoDen(BaseModel):
    co_quan_gui: str = Field(..., min_length=2, max_length=200)
    so_ky_hieu_goc: str = Field(..., min_length=1, max_length=50)
    ngay_den: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    trich_yeu: str = Field(..., min_length=3, max_length=300)


class CauHoi(BaseModel):
    cau_hoi: str = Field(..., min_length=3, max_length=500)


class TinNhan(BaseModel):
    tin_nhan: str = Field(..., min_length=2, max_length=500)


class XacNhan(BaseModel):
    token: str = Field(..., min_length=10, max_length=100)
    dong_y: bool


# ---------------- Thông tin chung ----------------
@app.get("/api/suc-khoe")
def suc_khoe():
    """Kiểm tra máy chủ sống và chế độ mô hình (ollama/offline)."""
    return {"ok": True, "llm": "ollama" if llm.co_ollama() else "offline"}


@app.get("/api/nguoi-dung")
def ds_nguoi_dung(db=Depends(lay_db)):
    return [dict(r) for r in db.execute("SELECT * FROM nguoi_dung ORDER BY ma")]


# ---------------- F1 Kiểm tra thể thức ----------------
@app.post("/api/kiem-tra")
async def kiem_tra(tep: UploadFile = File(...), _n: str = Depends(nguoi_dung)):
    raw = await tep.read(kiem_tra_the_thuc.GIOI_HAN_TEP + 1)             # chỉ trong bộ nhớ, không lưu
    return {"ten_tep": tep.filename, **kiem_tra_the_thuc.kiem_tra(raw)}


# ---------------- F2 Soạn dự thảo + F5 Trình duyệt ----------------
@app.post("/api/du-thao", status_code=201)
def tao_du_thao(d: DuThao, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    cac_y, nguon = soan_thao.dien_dat(d.loai, d.trich_yeu, [x.strip() for x in d.cac_y if x.strip()])
    nd = {**d.model_dump(exclude={"loai", "trich_yeu"}), "cac_y": cac_y, "nguon_noi_dung": nguon}
    return trinh_duyet.tao(db, n, d.loai, d.trich_yeu, nd)


@app.get("/api/du-thao")
def ds_du_thao(_n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return [trinh_duyet.lay(db, r[0]) for r in db.execute("SELECT id FROM van_ban ORDER BY id DESC")]


@app.get("/api/du-thao/{id_}")
def xem_du_thao(id_: int, _n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return trinh_duyet.lay(db, id_)


@app.get("/api/du-thao/{id_}/docx")
def tai_docx(id_: int, _n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    vb = trinh_duyet.lay(db, id_)
    so = so_van_ban.ky_hieu(vb["so_di"]["so"], vb["loai"]) if vb["so_di"] else None
    raw = soan_thao.dung_docx({"loai": vb["loai"], "trich_yeu": vb["trich_yeu"], **vb["noi_dung"]}, so)
    return Response(raw, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="du_thao_{id_}.docx"'})


@app.post("/api/du-thao/{id_}/chuyen")
def chuyen(id_: int, c: Chuyen, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return trinh_duyet.chuyen(db, n, id_, c.hanh_dong, c.y_kien)


# ---------------- F4 Sổ văn bản ----------------
@app.post("/api/so/di", status_code=201)
def so_di(s: SoDi, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return so_van_ban.cap_so_di(db, n, s.van_ban_id)


@app.post("/api/so/den", status_code=201)
def so_den(s: SoDen, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return so_van_ban.vao_so_den(db, n, s.co_quan_gui, s.so_ky_hieu_goc, s.ngay_den, s.trich_yeu)


@app.get("/api/so")
def so(nam: int | None = None, chieu: Literal["di", "den"] | None = None, _n: str = Depends(nguoi_dung),
       db=Depends(lay_db)):
    return so_van_ban.danh_sach(db, nam, chieu)


# ---------------- F3 Hỏi căn cứ ----------------
@app.post("/api/hoi")
def hoi(c: CauHoi):
    return rag.hoi(c.cau_hoi)


# ---------------- M8 Trợ lý (agent) ----------------
@app.post("/api/agent")
def tro_ly(t: TinNhan, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return agent.tro_chuyen(db, n, t.tin_nhan)


@app.post("/api/agent/xac-nhan")
def tro_ly_xac_nhan(x: XacNhan, n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return agent.xac_nhan(db, n, x.token, x.dong_y)


# ---------------- M9 Nhắc việc, nhật ký ----------------
@app.post("/api/nhac-viec")
def chay_nhac_viec(n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    if trinh_duyet.csdl_vai_tro(db, n) != "van_thu":
        raise HTTPException(403, "SAI_VAI_TRO")
    return nhac_viec.chay(db, n)


@app.get("/api/nhat-ky")
def nhat_ky(_n: str = Depends(nguoi_dung), db=Depends(lay_db)):
    return [dict(r) for r in db.execute("SELECT * FROM nhat_ky ORDER BY id DESC LIMIT 100")]


app.mount("/", StaticFiles(directory=config.GOC / "web", html=True), name="web")
