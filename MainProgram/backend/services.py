# -*- coding: utf-8 -*-
"""业务服务层：验证码发送、邮件模板渲染等"""
import random
import string
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from . import mailer
from .config import settings
from .models import EmailCode, EmailTemplate, User


def generate_code(length: int = None) -> str:
    length = length or settings.CODE_LENGTH
    return "".join(random.choices(string.digits, k=length))


def build_mail_context(**extra) -> dict:
    ctx = {
        "brand": settings.SMTP_SENDER_NAME,
        "year": datetime.now().year,
        "admin_contact": settings.ADMIN_CONTACT_EMAIL,
        "expires_minutes": settings.CODE_EXPIRE_SECONDS // 60,
        "username": "",
        "code": "",
    }
    ctx.update(extra)
    return ctx


def get_template(db: Session, code: str) -> EmailTemplate | None:
    return db.query(EmailTemplate).filter(EmailTemplate.code == code).first()


def send_code_email(db: Session, email: str, purpose: str) -> tuple[bool, str, str | None]:
    """
    发送邮箱验证码邮件。返回 (ok, message, dev_code)。
    purpose: register | reset
    """
    template_code = "register_code" if purpose == "register" else "reset_password"
    tpl = get_template(db, template_code)

    code = generate_code()
    expires = datetime.now() + timedelta(seconds=settings.CODE_EXPIRE_SECONDS)
    db.add(EmailCode(email=email, code=code, purpose=purpose, expires_at=expires))
    db.commit()

    user = db.query(User).filter(User.email == email).first()
    username = user.username if user else ""

    if tpl:
        subject = mailer.render_email_html(tpl.subject, build_mail_context(code=code, username=username))
        html = mailer.render_email_html(tpl.html_body, build_mail_context(code=code, username=username))
    else:
        subject = f"【{settings.SMTP_SENDER_NAME}】验证码：{code}"
        html = f"<p>您的验证码是：<b>{code}</b>，{settings.CODE_EXPIRE_SECONDS // 60} 分钟内有效。</p>"

    ok, msg = mailer.send_html_email(email, subject, html)
    if not ok and not settings.SMTP_USERNAME:
        # 开发模式：未配置 SMTP，回传验证码便于测试
        return True, "验证码已生成（开发模式：见控制台）", code
    return ok, msg, None  # 仅开发模式回传验证码；真实发送成功后不再回传


def verify_email_code(db: Session, email: str, code: str, purpose: str) -> tuple[bool, str]:
    """校验邮箱验证码：匹配、未使用、未过期；成功则标记已使用"""
    row = (
        db.query(EmailCode)
        .filter(EmailCode.email == email, EmailCode.purpose == purpose, EmailCode.code == code, EmailCode.used.is_(False))
        .order_by(EmailCode.id.desc())
        .first()
    )
    if not row:
        return False, "验证码错误或不存在"
    if datetime.now() > row.expires_at:
        return False, "验证码已过期，请重新获取"
    row.used = True
    db.commit()
    return True, "ok"


def check_resend_interval(db: Session, email: str, purpose: str) -> int:
    """检查距上次发送是否满足间隔，返回剩余等待秒数（0 表示可发送）"""
    latest = (
        db.query(EmailCode)
        .filter(EmailCode.email == email, EmailCode.purpose == purpose)
        .order_by(EmailCode.id.desc())
        .first()
    )
    if not latest:
        return 0
    elapsed = (datetime.now() - latest.created_at).total_seconds()
    if elapsed < settings.CODE_RESEND_SECONDS:
        return int(settings.CODE_RESEND_SECONDS - elapsed)
    return 0
