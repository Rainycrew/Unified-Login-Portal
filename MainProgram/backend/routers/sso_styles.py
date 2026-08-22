# -*- coding: utf-8 -*-
"""SSO 接入样式管理：预设样式（代码种子）+ 自定义样式（数据库），支持在线编辑与预览"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_admin
from ..models import App, SsoStyle
from ..schemas import SsoStyleCreate, SsoStyleUpdate

router = APIRouter(prefix="/api/admin/sso-styles", tags=["sso-styles"])


def _style_out(s: SsoStyle) -> dict:
    return {
        "id": s.id,
        "code": s.code,
        "name": s.name,
        "is_preset": s.is_preset,
        "position": s.position,
        "html": s.html,
        "css": s.css,
        "updated_at": s.updated_at.strftime("%Y-%m-%d %H:%M:%S") if s.updated_at else "",
    }


def _render(html: str, data: dict) -> str:
    out = html
    for k, v in data.items():
        out = out.replace("{{" + k + "}}", v)
    return out


# 示例数据（用于预览）
def _sample_data() -> dict:
    return {
        "avatar": '<span class="sso-avatar" style="background:#2563eb">张</span>',
        "name": "张三",
        "level": "Lv1 · 普通用户",
        "username": "zhangsan",
        "email": "zhangsan@qq.com",
    }


@router.get("")
def list_styles(_: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    styles = db.query(SsoStyle).order_by(SsoStyle.is_preset.desc(), SsoStyle.id).all()
    return {"ok": True, "styles": [_style_out(s) for s in styles]}


@router.post("")
def create_style(body: SsoStyleCreate, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    code = body.code.strip()
    if not code or not body.name.strip():
        raise HTTPException(status_code=400, detail="请填写样式标识与名称")
    if db.query(SsoStyle).filter(SsoStyle.code == code).first():
        raise HTTPException(status_code=400, detail="样式标识已存在")
    if body.position not in ("fixed", "scroll"):
        raise HTTPException(status_code=400, detail="定位方式不合法")
    s = SsoStyle(code=code, name=body.name.strip(), is_preset=False, position=body.position, html=body.html, css=body.css)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"ok": True, "message": "样式已创建", "style": _style_out(s)}


@router.put("/{style_id}")
def update_style(style_id: int, body: SsoStyleUpdate, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    s = db.get(SsoStyle, style_id)
    if not s:
        raise HTTPException(status_code=404, detail="样式不存在")
    if body.name:
        s.name = body.name.strip()
    if body.position:
        if body.position not in ("fixed", "scroll"):
            raise HTTPException(status_code=400, detail="定位方式不合法")
        s.position = body.position
    s.html = body.html
    s.css = body.css
    s.updated_at = datetime.now()
    db.commit()
    db.refresh(s)
    return {"ok": True, "message": "样式已保存", "style": _style_out(s)}


@router.delete("/{style_id}")
def delete_style(style_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    s = db.get(SsoStyle, style_id)
    if not s:
        raise HTTPException(status_code=404, detail="样式不存在")
    if s.is_preset:
        raise HTTPException(status_code=400, detail="预设样式不可删除")
    db.delete(s)
    db.commit()
    return {"ok": True, "message": "样式已删除"}


@router.post("/{style_id}/preview")
def preview_style(style_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    s = db.get(SsoStyle, style_id)
    if not s:
        raise HTTPException(status_code=404, detail="样式不存在")
    return {"ok": True, "html": _render(s.html, _sample_data()), "css": s.css}


@router.post("/preview")
def preview_raw(body: SsoStyleUpdate, _: None = Depends(get_current_admin)):
    """实时预览任意 HTML/CSS（编辑时用，不落库）"""
    return {"ok": True, "html": _render(body.html, _sample_data()), "css": body.css}


# ---------------------------------------------------------------------------
# 公开接口：根据应用获取样式（供 sso-client.js 拉取）
# ---------------------------------------------------------------------------
public_router = APIRouter(prefix="/api/sso", tags=["sso-style"])


@public_router.get("/style")
def get_app_style(app_id: str, db: Session = Depends(get_db)):
    app = db.query(App).filter(App.app_id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    style = db.query(SsoStyle).filter(SsoStyle.code == app.ui_mode).first()
    if not style:
        style = db.query(SsoStyle).filter(SsoStyle.code == "pill").first()
    if not style:
        raise HTTPException(status_code=404, detail="样式不存在")
    return {"ok": True, "code": style.code, "position": style.position, "html": style.html, "css": style.css}
