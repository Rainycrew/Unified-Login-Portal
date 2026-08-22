# -*- coding: utf-8 -*-
"""应用配置：从 .env 读取所有密钥与参数（pydantic-settings）"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 项目根目录（backend/config.py 的上一级）
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ---- 应用 ----
    APP_NAME: str = "XiaoWu统一登录门户"
    SECRET_KEY: str = "please-change-me"
    DATABASE_URL: str = "sqlite:///./portal.db"

    # ---- SMTP（阿里云免费域名邮箱：smtp.qiye.aliyun.com）----
    SMTP_HOST: str = "smtp.qiye.aliyun.com"
    SMTP_PORT: int = 465
    SMTP_USE_SSL: bool = True
    SMTP_USE_TLS: bool = False
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_SENDER_NAME: str = "XiaoWu统一登录门户"

    # ---- 管理员后台 ----
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123456"
    ADMIN_CONTACT_EMAIL: str = "rainycrew@qq.com"
    ADMIN_SECRET_KEY: str = ""          # 管理员密钥登录（密钥文件内容，留空则禁用）

    # ---- 验证码 ----
    CODE_EXPIRE_SECONDS: int = 180      # 邮箱验证码 3 分钟
    CODE_RESEND_SECONDS: int = 60       # 发送间隔 60 秒
    CODE_LENGTH: int = 6                # 邮箱验证码位数
    CAPTCHA_EXPIRE_SECONDS: int = 300   # 图形验证码 5 分钟
    CAPTCHA_LENGTH: int = 4             # 图形验证码字符数

    # ---- 会话 ----
    SESSION_DAYS: int = 7               # 普通会话 7 天
    REMEMBER_DAYS: int = 30             # 自动登录 30 天
    ADMIN_SESSION_DAYS: int = 1         # 管理员会话 1 天


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
