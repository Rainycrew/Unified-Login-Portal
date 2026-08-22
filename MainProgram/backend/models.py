# -*- coding: utf-8 -*-
"""ORM 数据模型"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(50), default="", nullable=False)          # 真实姓名
    level = Column(Integer, default=1, nullable=False)             # 用户等级
    is_active = Column(Boolean, default=True, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class EmailCode(Base):
    __tablename__ = "email_codes"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(120), index=True, nullable=False)
    code = Column(String(10), nullable=False)
    purpose = Column(String(30), index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    used = Column(Boolean, default=False, nullable=False)


class Captcha(Base):
    __tablename__ = "captchas"

    id = Column(String(36), primary_key=True, index=True)
    code = Column(String(10), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    used = Column(Boolean, default=False, nullable=False)


class RememberToken(Base):
    __tablename__ = "remember_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    token_hash = Column(String(128), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    subject = Column(String(200), nullable=False)
    html_body = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)


class App(Base):
    """第三方接入应用（SSO OAuth 客户端）"""
    __tablename__ = "apps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255), default="", nullable=False)   # 应用简介
    app_id = Column(String(32), unique=True, index=True, nullable=False)
    app_secret = Column(String(64), nullable=False)
    redirect_uri = Column(String(255), nullable=False)
    min_level = Column(Integer, default=1, nullable=False)          # 最低访问等级
    ui_mode = Column(String(20), default="pill", nullable=False)    # 登录态展示模式：pill/bar/minimal/none
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class AuthCode(Base):
    """SSO 授权码（一次性、短时效）"""
    __tablename__ = "auth_codes"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(64), unique=True, index=True, nullable=False)
    app_id = Column(String(32), index=True, nullable=False)
    user_id = Column(Integer, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class SsoStyle(Base):
    """SSO 登录态展示样式（预设样式 is_preset=True 存代码种子；自定义样式存数据库）"""
    __tablename__ = "sso_styles"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    is_preset = Column(Boolean, default=False, nullable=False)
    position = Column(String(20), default="fixed", nullable=False)  # fixed 浮动 / scroll 随页面滚动
    html = Column(Text, nullable=False)
    css = Column(Text, default="", nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
