# -*- coding: utf-8 -*-
"""认证路由：图形验证码 / 注册 / 登录 / 忘记密码 / 重置密码 / 退出"""
import re
import secrets
import time
from datetime import datetime, timedelta

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import captcha, security, services
from ..config import settings
from ..database import SessionLocal, get_db
from ..deps import get_current_user
from ..models import App, RememberToken, User
from ..schemas import (
    ForgotRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    SendCodeRequest,
    UserOut,
)

router = APIRouter(prefix="/api", tags=["auth"])

# 登录失败限流（内存版）
_LOGIN_FAILURES: dict[str, list[float]] = {}
_MAX_FAILURES = 5
_FAILURE_WINDOW = 15 * 60


def _valid_username(username: str) -> bool:
    return re.match(r"^[A-Za-z0-9_\u4e00-\u9fa5]{2,20}$", username) is not None


def _set_auth_cookie(response: Response, user: User, remember: bool):
    """写入会话 Cookie，并在需要时签发自动登录令牌"""
    session_token = security.user_session.create({"user_id": user.id})
    response.set_cookie(
        "session", session_token,
        max_age=settings.SESSION_DAYS * 86400, httponly=True, samesite="lax",
    )
    if remember:
        raw = secrets.token_urlsafe(32)
        expires = datetime.now() + timedelta(days=settings.REMEMBER_DAYS)
        response.set_cookie(
            "remember_token", raw,
            max_age=settings.REMEMBER_DAYS * 86400, httponly=True, samesite="lax",
        )
        db = SessionLocal()
        try:
            db.add(RememberToken(user_id=user.id, token_hash=security.sha256(raw), expires_at=expires))
            db.commit()
        finally:
            db.close()


@router.get("/captcha")
def get_captcha():
    return captcha.create_captcha()


@router.get("/public-info")
def public_info():
    """公开信息（非敏感），用于前端展示品牌与联系邮箱"""
    return {"brand": settings.APP_NAME, "contact_email": settings.ADMIN_CONTACT_EMAIL}


@router.post("/send-code")
def send_code(body: SendCodeRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    purpose = body.purpose

    if purpose == "register" and db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")

    remain = services.check_resend_interval(db, email, purpose)
    if remain > 0:
        raise HTTPException(status_code=429, detail=f"发送过于频繁，请 {remain} 秒后再试")

    ok, msg, dev_code = services.send_code_email(db, email, purpose)
    if not ok:
        raise HTTPException(status_code=500, detail=msg)

    result = {"ok": True, "message": msg, "expires_in": settings.CODE_EXPIRE_SECONDS}
    if dev_code:
        result["dev_code"] = dev_code
    return result


@router.post("/register")
def register(body: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    username = body.username.strip()
    name = (body.name or "").strip()
    email = body.email.lower()
    password = body.password

    if not _valid_username(username):
        raise HTTPException(status_code=400, detail="用户名需为 2-20 位字母、数字、下划线或中文")
    if len(name) > 50:
        raise HTTPException(status_code=400, detail="姓名长度不能超过 50 个字符")
    if len(password) < 6 or len(password) > 32:
        raise HTTPException(status_code=400, detail="密码长度需为 6-32 位")

    # 图形验证码（后端校验，一次性）
    if not captcha.verify_captcha(body.captcha_id, body.captcha_code):
        raise HTTPException(status_code=400, detail="图形验证码错误或已过期")

    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="该用户名已被占用")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")

    valid, msg = services.verify_email_code(db, email, body.code, "register")
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    user = User(
        username=username,
        email=email,
        password_hash=security.hash_password(password),
        name=name,
        level=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    _set_auth_cookie(response, user, remember=False)
    return {"ok": True, "message": "注册成功", "user": UserOut.model_validate(user).model_dump()}


@router.post("/login")
def login(body: LoginRequest, response: Response, db: Session = Depends(get_db)):
    account = body.account.strip()
    now = time.time()
    attempts = [t for t in _LOGIN_FAILURES.get(account, []) if now - t < _FAILURE_WINDOW]
    if len(attempts) >= _MAX_FAILURES:
        remain = int(_FAILURE_WINDOW - (now - attempts[0]))
        raise HTTPException(status_code=429, detail=f"尝试次数过多，请 {remain // 60 + 1} 分钟后再试")
    _LOGIN_FAILURES[account] = attempts

    user = db.query(User).filter((User.username == account) | (User.email == account)).first()
    if not user or not security.verify_password(body.password, user.password_hash):
        _LOGIN_FAILURES[account].append(now)
        raise HTTPException(status_code=400, detail="账号或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用，请联系管理员")

    _LOGIN_FAILURES.pop(account, None)
    _set_auth_cookie(response, user, body.remember)
    return {"ok": True, "message": "登录成功", "user": UserOut.model_validate(user).model_dump()}


@router.post("/forgot")
def forgot(body: ForgotRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    if not db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="该邮箱未注册")

    remain = services.check_resend_interval(db, email, "reset")
    if remain > 0:
        raise HTTPException(status_code=429, detail=f"发送过于频繁，请 {remain} 秒后再试")

    ok, msg, dev_code = services.send_code_email(db, email, "reset")
    if not ok:
        raise HTTPException(status_code=500, detail=msg)

    result = {"ok": True, "message": msg, "expires_in": settings.CODE_EXPIRE_SECONDS}
    if dev_code:
        result["dev_code"] = dev_code
    return result


@router.post("/reset-password")
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    if len(body.new_password) < 6 or len(body.new_password) > 32:
        raise HTTPException(status_code=400, detail="密码长度需为 6-32 位")

    valid, msg = services.verify_email_code(db, email, body.code, "reset")
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=400, detail="该邮箱未注册")

    user.password_hash = security.hash_password(body.new_password)
    db.query(RememberToken).filter(RememberToken.user_id == user.id).delete()
    db.commit()

    return {"ok": True, "message": "密码已重置，请使用新密码登录"}


@router.post("/logout")
def logout(response: Response, remember_token: str | None = Cookie(default=None, alias="remember_token")):
    if remember_token:
        db = SessionLocal()
        try:
            db.query(RememberToken).filter(RememberToken.token_hash == security.sha256(remember_token)).delete()
            db.commit()
        finally:
            db.close()
    response.delete_cookie("session")
    response.delete_cookie("remember_token")
    return {"ok": True, "message": "已安全退出"}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"ok": True, "user": UserOut.model_validate(user).model_dump()}


@router.get("/portal/apps")
def portal_apps(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """应用广场：返回所有启用中的接入应用，并标记当前用户是否有权访问"""
    apps = db.query(App).filter(App.is_active.is_(True)).order_by(App.min_level, App.id).all()
    result = []
    for a in apps:
        result.append({
            "id": a.id,
            "name": a.name,
            "description": a.description,
            "app_id": a.app_id,
            "min_level": a.min_level,
            "accessible": user.level >= a.min_level,
        })
    return {"ok": True, "user_level": user.level, "apps": result}
