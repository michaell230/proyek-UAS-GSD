"""FastAPI application entrypoint for the FMIPA UNESA Thesis Supervisor Recommender."""

from __future__ import annotations

from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.engine import SupervisorRecommenderEngine
from app.model_defs import UAS_ROOT


@lru_cache(maxsize=1)
def get_engine() -> SupervisorRecommenderEngine:
    return SupervisorRecommenderEngine()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    get_engine()
    yield


app = FastAPI(
    title="Sistem Rekomendasi Dosen Pembimbing Skripsi — FMIPA UNESA",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(UAS_ROOT / "app" / "static")), name="static")
app.mount("/outputs", StaticFiles(directory=str(UAS_ROOT / "outputs")), name="outputs")
templates = Jinja2Templates(directory=str(UAS_ROOT / "app" / "templates"))


class RecommendRequest(BaseModel):
    judul: str = Field(..., min_length=1, max_length=500)
    abstrak: str = Field(default="", max_length=4000)
    filter_prodi: str = Field(default="S1 Sains Data", max_length=100)
    top_n: int = Field(default=5, ge=1, le=20)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    meta = get_engine().get_metadata()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"meta": meta},
    )


@app.get("/api/meta")
async def api_meta():
    return get_engine().get_metadata()


@app.post("/api/recommend")
async def api_recommend(payload: RecommendRequest):
    if not payload.judul.strip():
        raise HTTPException(status_code=400, detail="Judul rencana skripsi wajib diisi.")
    return get_engine().recommend(
        judul=payload.judul,
        abstrak=payload.abstrak,
        filter_prodi=payload.filter_prodi,
        top_n=payload.top_n,
    )


@app.get("/api/lecturers")
async def api_lecturers(
    prodi: str = Query(default=""),
    field: str = Query(default=""),
    subfield: str = Query(default=""),
    q: str = Query(default=""),
):
    return get_engine().list_lecturers(prodi=prodi, field=field, subfield=subfield, q=q)


@app.get("/api/lecturers/{author_id}")
async def api_lecturer_detail(author_id: str):
    detail = get_engine().get_lecturer_detail(author_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Profil dosen tidak ditemukan.")
    return detail


@app.get("/api/evaluation")
async def api_evaluation():
    return get_engine().get_evaluation()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
