from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import init_db
from .routers import health, records, repair, review, upload
from .ui import get_page_html


settings.ensure_directories()


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.ensure_directories()
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=settings.cors_origins != ("*",),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(records.router)
app.include_router(review.router)
app.include_router(repair.router)

app.mount("/files", StaticFiles(directory=str(settings.data_dir)), name="files")


@app.get("/")
def root() -> HTMLResponse:
    return HTMLResponse(content=get_page_html(settings.ui_mode))


@app.get("/review")
def review_page() -> HTMLResponse:
    return HTMLResponse(content=get_page_html("review"))


@app.get("/repair")
def repair_page() -> HTMLResponse:
    return HTMLResponse(content=get_page_html("repair"))


@app.get("/demo")
def demo_page() -> HTMLResponse:
    return HTMLResponse(content=get_page_html("demo"))

