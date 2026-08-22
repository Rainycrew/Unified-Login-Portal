# -*- coding: utf-8 -*-
"""邮件模块：HTML 模板渲染 + SMTP 发送（阿里云免费域名邮箱）"""
import smtplib
from email.header import Header
from email.mime.text import MIMEText
from email.utils import formataddr

from jinja2 import Template, TemplateError

from .config import settings


def render_email_html(html_template: str, context: dict) -> str:
    """用 Jinja2 渲染 HTML 邮件模板"""
    return Template(html_template).render(**context)


def send_html_email(to_email: str, subject: str, html_body: str) -> tuple[bool, str]:
    """发送 HTML 邮件，返回 (ok, message)"""
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        return False, "SMTP 尚未配置，请先填写 .env 中的邮箱账号与授权码"

    msg = MIMEText(html_body, "html", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    # 关键：用 formataddr 正确编码发件人显示名，保留邮箱地址不被编码（否则 QQ 邮箱会 550 拒收）
    msg["From"] = formataddr((settings.SMTP_SENDER_NAME, settings.SMTP_USERNAME))
    msg["To"] = to_email

    server = None
    try:
        if settings.SMTP_USE_SSL:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15)
        else:
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15)
            if settings.SMTP_USE_TLS:
                server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USERNAME, [to_email], msg.as_string())
        return True, "邮件已发送"
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP 认证失败：请检查 .env 中的账号与授权码"
    except smtplib.SMTPException as e:
        return False, f"邮件发送失败：{e}"
    except Exception as e:  # noqa: BLE001
        return False, f"邮件发送异常：{e}"
    finally:
        if server is not None:
            try:
                server.quit()
            except Exception:  # noqa: BLE001
                pass


def render_template_safely(html_template: str, context: dict) -> str:
    """安全渲染（用于预览，捕获模板语法错误）"""
    try:
        return render_email_html(html_template, context)
    except TemplateError as e:
        return f"<pre style='color:#dc2626;font-family:monospace'>模板渲染错误：{e}</pre>"
