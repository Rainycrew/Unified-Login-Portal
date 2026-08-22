# -*- coding: utf-8 -*-
"""管理员路由：登录 / 用户账号管理"""
import hmac

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import security
from ..config import settings
from ..database import get_db
from ..deps import get_current_admin
from ..models import RememberToken, User
from ..schemas import AdminKeyLoginRequest, AdminLoginRequest, ResetUserPasswordRequest, UpdateUserRequest, UserOut

router = APIRouter(prefix="/api/admin", tags=["admin"])

# 管理员密码哈希（进程启动时计算一次）
_ADMIN_PASSWORD_HASH = security.hash_password(settings.ADMIN_PASSWORD)


def _set_admin_cookie(response: Response) -> dict:
    token = security.admin_session.create({"is_admin": True})
    response.set_cookie(
        "admin_session", token,
        max_age=settings.ADMIN_SESSION_DAYS * 86400, httponly=True, samesite="lax",
    )
    return {"ok": True, "message": "管理员登录成功"}


@router.post("/login")
def admin_login(body: AdminLoginRequest, response: Response):
    if body.username != settings.ADMIN_USERNAME or not security.verify_password(
        body.password, _ADMIN_PASSWORD_HASH
    ):
        raise HTTPException(status_code=400, detail="管理员账号或密码错误")
    return _set_admin_cookie(response)


@router.post("/login-with-key")
def admin_login_with_key(body: AdminKeyLoginRequest, response: Response):
    """密钥文件登录：粘贴密钥（或上传密钥文件读取内容）校验"""
    expected = (settings.ADMIN_SECRET_KEY or "").strip()
    if not expected:
        raise HTTPException(status_code=400, detail="密钥登录未启用，请在 .env 中配置 ADMIN_SECRET_KEY")
    supplied = (body.secret_key or "").strip()
    if not supplied or not hmac.compare_digest(expected, supplied):
        raise HTTPException(status_code=400, detail="密钥错误")
    return _set_admin_cookie(response)


@router.post("/logout")
def admin_logout(response: Response):
    response.delete_cookie("admin_session")
    return {"ok": True, "message": "已退出管理后台"}


@router.get("/me")
def admin_me(_: None = Depends(get_current_admin)):
    return {"ok": True, "username": settings.ADMIN_USERNAME, "contact_email": settings.ADMIN_CONTACT_EMAIL}


@router.get("/stats")
def admin_stats(_: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    total = db.query(User).count()
    active = db.query(User).filter(User.is_active.is_(True)).count()
    return {"ok": True, "total": total, "active": active, "disabled": total - active}


@router.get("/users")
def list_users(_: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.desc()).all()
    return {"ok": True, "users": [UserOut.model_validate(u).model_dump() for u in users]}


@router.post("/users/{user_id}/toggle-active")
def toggle_user(user_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.is_active = not user.is_active
    # 禁用时吊销其自动登录令牌
    if not user.is_active:
        db.query(RememberToken).filter(RememberToken.user_id == user.id).delete()
    db.commit()
    return {"ok": True, "is_active": user.is_active, "message": "已启用" if user.is_active else "已禁用"}


@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    body: UpdateUserRequest,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """编辑用户：姓名、等级"""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if len((body.name or "").strip()) > 50:
        raise HTTPException(status_code=400, detail="姓名长度不能超过 50 个字符")
    if body.level < 1 or body.level > 3:
        raise HTTPException(status_code=400, detail="等级需为 1-3（1普通用户 / 2 SVIP / 3 管理员）")
    user.name = (body.name or "").strip()
    user.level = body.level
    db.commit()
    db.refresh(user)
    return {"ok": True, "message": "已更新", "user": UserOut.model_validate(user).model_dump()}


@router.post("/users/{user_id}/reset-password")
def reset_user_password(
    user_id: int,
    body: ResetUserPasswordRequest,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    new_password = security.generate_random_password()
    user.password_hash = security.hash_password(new_password)
    db.query(RememberToken).filter(RememberToken.user_id == user.id).delete()
    db.commit()

    sent = False
    if body.send_email:
        ok, msg = _send_new_password_email(db, user, new_password)
        sent = ok

    return {"ok": True, "new_password": new_password, "email_sent": sent, "message": "密码已重置"}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.query(RememberToken).filter(RememberToken.user_id == user.id).delete()
    db.delete(user)
    db.commit()
    return {"ok": True, "message": "账号已删除"}


# ---------------------------------------------------------------------------
def _send_new_password_email(db: Session, user: User, new_password: str) -> tuple[bool, str]:
    from .. import mailer
    subject = f"【{settings.SMTP_SENDER_NAME}】账号密码已重置"
    html = (
        f"<p>您好，{user.username}：</p>"
        f"<p>管理员已重置您的账号密码，新密码为：<b>{new_password}</b></p>"
        f"<p>请尽快登录并修改密码。</p>"
    )
    return mailer.send_html_email(user.email, subject, html)
