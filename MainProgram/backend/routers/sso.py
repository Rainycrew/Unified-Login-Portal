# -*- coding: utf-8 -*-
"""SSO 单点登录（OAuth2 授权码简化流程）

第三方网站接入步骤：
1. 在管理后台「应用管理」注册应用，获得 app_id / app_secret 并配置回调地址 redirect_uri。
2. 用户访问第三方网站受保护内容 → 未登录则 302 到：
   GET /sso/authorize?app_id=xxx&redirect_uri=xxx
3. 门户校验登录态：未登录跳登录页（登录后回跳），已登录则生成一次性 code 并 302 回 redirect_uri?code=xxx
4. 第三方后端用 code 调 POST /sso/token（带 app_id/app_secret）换取用户信息，建立本地会话。
"""
import secrets
from datetime import datetime, timedelta
from urllib.parse import quote, urlencode, urlparse

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_optional_user
from ..models import App, AuthCode, User
from ..schemas import SSOTokenRequest, UserOut

router = APIRouter(prefix="/sso", tags=["sso"])


def _authorize_url(app_id: str, redirect_uri: str) -> str:
    return f"/sso/authorize?app_id={quote(app_id)}&redirect_uri={quote(redirect_uri, safe='')}"


@router.get("/authorize")
def authorize(
    app_id: str,
    redirect_uri: str = "",
    request: Request = None,
    db: Session = Depends(get_db),
):
    """授权入口：校验应用与登录态，签发授权码"""
    app = db.query(App).filter(App.app_id == app_id).first()
    if not app:
        return RedirectResponse("/?sso_error=" + quote("应用不存在或未注册"))
    if not app.is_active:
        return RedirectResponse("/?sso_error=" + quote("应用已被禁用"))
    if redirect_uri:
        # 允许回调地址携带额外 query 参数，但 scheme+域名+路径必须一致
        a = urlparse(redirect_uri)
        b = urlparse(app.redirect_uri)
        if (a.scheme, a.netloc, a.path) != (b.scheme, b.netloc, b.path):
            return RedirectResponse("/?sso_error=" + quote("回调地址不匹配"))

    user = get_optional_user(request, db)
    if not user:
        # 未登录 → 跳登录页，登录成功后回跳授权入口（保留原回调参数）
        target = redirect_uri or app.redirect_uri
        next_url = _authorize_url(app_id, target)
        return RedirectResponse("/?next=" + quote(next_url))

    # 等级权限校验：用户等级需达到应用要求的最低等级
    if user.level < app.min_level:
        return RedirectResponse(
            "/?sso_error=" + quote(f"当前等级 Lv{user.level} 无权访问「{app.name}」，需要 Lv{app.min_level}")
        )

    # 签发一次性授权码（5 分钟有效）
    code = secrets.token_urlsafe(32)
    db.add(AuthCode(code=code, app_id=app_id, user_id=user.id, expires_at=datetime.now() + timedelta(minutes=5)))
    db.commit()

    target = redirect_uri or app.redirect_uri
    sep = "&" if "?" in target else "?"
    return RedirectResponse(f"{target}{sep}code={quote(code)}")


@router.post("/token")
def token(body: SSOTokenRequest, db: Session = Depends(get_db)):
    """用授权码换取用户信息（第三方后端调用）"""
    app = db.query(App).filter(
        App.app_id == body.app_id,
        App.app_secret == body.app_secret,
        App.is_active.is_(True),
    ).first()
    if not app:
        raise HTTPException(status_code=400, detail="应用校验失败")

    auth_code = db.query(AuthCode).filter(
        AuthCode.code == body.code,
        AuthCode.app_id == body.app_id,
        AuthCode.used.is_(False),
    ).first()
    if not auth_code:
        raise HTTPException(status_code=400, detail="授权码无效")
    if datetime.now() > auth_code.expires_at:
        raise HTTPException(status_code=400, detail="授权码已过期")

    user = db.get(User, auth_code.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=400, detail="用户不可用")

    auth_code.used = True
    db.commit()

    return {"ok": True, "user": UserOut.model_validate(user).model_dump()}
