# -*- coding: utf-8 -*-
"""FastAPI 依赖：当前用户 / 管理员 解析"""
from fastapi import Cookie, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from . import security
from .database import get_db
from .models import RememberToken, User


def get_optional_user(request: Request, db: Session) -> User | None:
    """解析当前用户（不抛异常，未登录返回 None），用于 SSO 授权入口等场景"""
    session = request.cookies.get("session")
    remember_token = request.cookies.get("remember_token")

    user = None
    if session:
        data = security.user_session.load(session)
        if data and "user_id" in data:
            user = db.get(User, data["user_id"])

    if user is None and remember_token:
        token_hash = security.sha256(remember_token)
        user = (
            db.query(User)
            .join(RememberToken, RememberToken.user_id == User.id)
            .filter(RememberToken.token_hash == token_hash)
            .first()
        )

    if user and user.is_active:
        return user
    return None


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    session: str | None = Cookie(default=None, alias="session"),
    remember_token: str | None = Cookie(default=None, alias="remember_token"),
) -> User:
    user = get_optional_user(request, db)
    if user is None:
        raise HTTPException(status_code=401, detail="未登录")
    return user


def get_current_admin(
    request: Request,
    admin_session: str | None = Cookie(default=None, alias="admin_session"),
) -> None:
    if not admin_session:
        raise HTTPException(status_code=401, detail="管理员未登录")
    data = security.admin_session.load(admin_session)
    if not data or not data.get("is_admin"):
        raise HTTPException(status_code=401, detail="管理员未登录")
    return None
