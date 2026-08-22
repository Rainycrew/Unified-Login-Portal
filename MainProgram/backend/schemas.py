# -*- coding: utf-8 -*-
"""Pydantic 请求/响应模型"""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# ---- 认证 ----
class SendCodeRequest(BaseModel):
    email: EmailStr
    purpose: str = Field(default="register", pattern="^(register|reset)$")


class RegisterRequest(BaseModel):
    username: str
    name: str = ""
    email: EmailStr
    password: str
    code: str
    captcha_id: str
    captcha_code: str


class LoginRequest(BaseModel):
    account: str
    password: str
    remember: bool = False


class ForgotRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    code: str
    new_password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    name: str
    level: int
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ---- 管理员 ----
class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminKeyLoginRequest(BaseModel):
    secret_key: str


class ResetUserPasswordRequest(BaseModel):
    send_email: bool = False


class UpdateUserRequest(BaseModel):
    name: str = ""
    level: int = 1


# ---- SSO / 应用管理 ----
class AppCreate(BaseModel):
    name: str
    redirect_uri: str
    description: str = ""
    min_level: int = 1
    ui_mode: str = "pill"


class AppUIModeUpdate(BaseModel):
    ui_mode: str


class SSOTokenRequest(BaseModel):
    app_id: str
    app_secret: str
    code: str


# ---- SSO 接入样式 ----
class SsoStyleCreate(BaseModel):
    code: str
    name: str
    position: str = "fixed"
    html: str = ""
    css: str = ""


class SsoStyleUpdate(BaseModel):
    name: str = ""
    position: str = ""
    html: str = ""
    css: str = ""


class EmailTemplateUpdate(BaseModel):
    subject: str
    html_body: str


class EmailTemplateCreate(BaseModel):
    code: str
    name: str
    subject: str = ""
    html_body: str = ""


class PreviewRequest(BaseModel):
    html_body: str
    subject: str = ""
