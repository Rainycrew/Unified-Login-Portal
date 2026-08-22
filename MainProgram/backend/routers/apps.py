# -*- coding: utf-8 -*-
"""第三方应用管理（SSO OAuth 客户端，管理员权限）"""
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_admin
from ..models import App
from ..schemas import AppCreate, AppUIModeUpdate

router = APIRouter(prefix="/api/admin/apps", tags=["apps"])


def _app_out(a: App) -> dict:
    return {
        "id": a.id,
        "name": a.name,
        "description": a.description,
        "app_id": a.app_id,
        "app_secret": a.app_secret,
        "redirect_uri": a.redirect_uri,
        "min_level": a.min_level,
        "ui_mode": a.ui_mode,
        "is_active": a.is_active,
        "created_at": a.created_at.strftime("%Y-%m-%d %H:%M:%S") if a.created_at else "",
    }


@router.get("")
def list_apps(_: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    apps = db.query(App).order_by(App.id.desc()).all()
    return {"ok": True, "apps": [_app_out(a) for a in apps]}


@router.post("")
def create_app(body: AppCreate, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    name = body.name.strip()
    redirect_uri = body.redirect_uri.strip()
    if not name:
        raise HTTPException(status_code=400, detail="请填写应用名称")
    if not redirect_uri.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="回调地址需以 http:// 或 https:// 开头")
    if body.min_level < 1 or body.min_level > 3:
        raise HTTPException(status_code=400, detail="最低等级需为 1-3")
    if body.ui_mode not in ("pill", "bar", "minimal", "none"):
        raise HTTPException(status_code=400, detail="展示模式不合法")

    app = App(
        name=name,
        description=(body.description or "").strip(),
        app_id=secrets.token_hex(8),
        app_secret=secrets.token_hex(16),
        redirect_uri=redirect_uri,
        min_level=body.min_level,
        ui_mode=body.ui_mode,
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {"ok": True, "message": "应用已创建", "app": _app_out(app)}


@router.post("/{app_id}/toggle-active")
def toggle_app(app_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    app = db.get(App, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    app.is_active = not app.is_active
    db.commit()
    return {"ok": True, "is_active": app.is_active}


@router.post("/{app_id}/ui-mode")
def set_ui_mode(app_id: int, body: AppUIModeUpdate, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    """一键切换应用的登录态展示样式"""
    app = db.get(App, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    app.ui_mode = body.ui_mode
    db.commit()
    return {"ok": True, "message": "样式已切换", "ui_mode": app.ui_mode}


@router.delete("/{app_id}")
def delete_app(app_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    app = db.get(App, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    db.delete(app)
    db.commit()
    return {"ok": True, "message": "应用已删除"}


@router.post("/{app_id}/reset-secret")
def reset_secret(app_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    """重置应用密钥（密钥泄露时使用）"""
    app = db.get(App, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    app.app_secret = secrets.token_hex(16)
    db.commit()
    db.refresh(app)
    return {"ok": True, "message": "密钥已重置", "app_secret": app.app_secret}
