# -*- coding: utf-8 -*-
"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, settings
from .database import init_db
from .routers import admin, apps, auth, email_templates, sso, sso_styles

STATIC_DIR = BASE_DIR / "static"
PAGES_DIR = BASE_DIR / "pages"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

# 静态资源
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# 路由
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(email_templates.router)
app.include_router(apps.router)
app.include_router(sso.router)
app.include_router(sso_styles.router)
app.include_router(sso_styles.public_router)


@app.get("/", include_in_schema=False)
def page_index():
    return FileResponse(PAGES_DIR / "index.html")


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/{page_name}", include_in_schema=False)
def page_any(page_name: str):
    """通用页面路由：自动匹配 pages/ 目录下的 .html 文件（如 /00 → 00.html）"""
    if page_name.endswith(".html"):
        page_name = page_name[:-5]
    file = PAGES_DIR / f"{page_name}.html"
    if file.is_file():
        return FileResponse(file)
    raise HTTPException(status_code=404, detail="页面不存在")
