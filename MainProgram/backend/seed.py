# -*- coding: utf-8 -*-
"""邮件模板种子数据（首次启动写入）"""
from sqlalchemy.orm import Session

from .models import App, EmailTemplate, SsoStyle

_BASE_WRAPPER = """
<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f1f5f9;font-family:-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:32px 16px;">
    <tr><td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;">
        <!-- 头部 -->
        <tr><td style="background:#0f172a;padding:28px 32px;border-radius:12px 12px 0 0;">
          <table role="presentation" width="100%"><tr>
            <td style="font-size:18px;font-weight:700;color:#ffffff;">{{ brand }}</td>
          </tr></table>
        </td></tr>
        <!-- 正文 -->
        <tr><td style="background:#ffffff;padding:32px;border-left:1px solid #e2e8f0;border-right:1px solid #e2e8f0;">
          {{ body }}
        </td></tr>
        <!-- 页脚 -->
        <tr><td style="background:#f8fafc;padding:20px 32px;border-radius:0 0 12px 12px;border:1px solid #e2e8f0;border-top:none;">
          <p style="margin:0;font-size:12px;color:#94a3b8;line-height:1.6;">
            此邮件由系统自动发送，请勿直接回复。如非本人操作，请忽略本邮件。<br>
            如需帮助，请联系管理员：{{ admin_contact }}
          </p>
        </td></tr>
      </table>
      <p style="margin:16px 0 0;font-size:12px;color:#cbd5e1;">© {{ year }} {{ brand }} · 统一登录门户</p>
    </td></tr>
  </table>
</body>
</html>
"""

REGISTER_BODY = """
<h2 style="margin:0 0 16px;font-size:20px;color:#0f172a;">邮箱验证码</h2>
<p style="margin:0 0 24px;font-size:14px;color:#475569;line-height:1.7;">您好{{ ('，' + username) if username else '' }}！您正在注册 {{ brand }} 账户，请输入以下验证码完成验证：</p>
<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:20px;text-align:center;margin:0 0 24px;">
  <span style="font-size:32px;font-weight:700;letter-spacing:8px;color:#2563eb;">{{ code }}</span>
</div>
<p style="margin:0;font-size:13px;color:#94a3b8;line-height:1.7;">验证码 <strong style="color:#ef4444;">{{ expires_minutes }} 分钟</strong> 内有效，请勿泄露给他人。</p>
"""

RESET_BODY = """
<h2 style="margin:0 0 16px;font-size:20px;color:#0f172a;">重置密码验证码</h2>
<p style="margin:0 0 24px;font-size:14px;color:#475569;line-height:1.7;">您好{{ ('，' + username) if username else '' }}！您正在申请重置 {{ brand }} 账户密码，请输入以下验证码：</p>
<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:20px;text-align:center;margin:0 0 24px;">
  <span style="font-size:32px;font-weight:700;letter-spacing:8px;color:#2563eb;">{{ code }}</span>
</div>
<p style="margin:0;font-size:13px;color:#94a3b8;line-height:1.7;">验证码 <strong style="color:#ef4444;">{{ expires_minutes }} 分钟</strong> 内有效。若非本人操作，说明您的邮箱可能已被他人尝试登录，请尽快修改密码。</p>
"""


def _build_register_html() -> str:
    return _BASE_WRAPPER.replace("{{ body }}", REGISTER_BODY)


def _build_reset_html() -> str:
    return _BASE_WRAPPER.replace("{{ body }}", RESET_BODY)


DEFAULT_TEMPLATES = [
    {
        "code": "register_code",
        "name": "注册验证码",
        "subject": "【{{ brand }}】邮箱验证码：{{ code }}",
        "html_body": _build_register_html(),
    },
    {
        "code": "reset_password",
        "name": "重置密码验证码",
        "subject": "【{{ brand }}】重置密码验证码：{{ code }}",
        "html_body": _build_reset_html(),
    },
]


def seed_email_templates(db: Session):
    for tpl in DEFAULT_TEMPLATES:
        exists = db.query(EmailTemplate).filter(EmailTemplate.code == tpl["code"]).first()
        if not exists:
            db.add(EmailTemplate(**tpl))
    db.commit()


def seed_demo_app(db: Session):
    """创建本地演示应用（SSO Demo，固定凭证，仅用于本地演示）"""
    exists = db.query(App).filter(App.app_id == "demo-client-local").first()
    if not exists:
        db.add(App(
            name="示例应用站",
            description="一个演示 SSO 单点登录的第三方网站，所有用户可访问",
            app_id="demo-client-local",
            app_secret="demo-secret-for-local-demo",
            redirect_uri="http://127.0.0.1:5000/sso-demo",
            min_level=1,
        ))
        db.commit()


# ---------------------------------------------------------------------------
# SSO 登录态展示样式（预设）
# 模板变量：{{avatar}} 头像、{{name}} 显示名、{{level}} 等级、{{username}} 用户名、{{email}} 邮箱
# ---------------------------------------------------------------------------
_FONT = "-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif"

PRESET_STYLES = [
    {
        "code": "pill",
        "name": "胶囊（推荐）",
        "position": "fixed",
        "html": (
            '<div class="sso-pill">{{avatar}}'
            '<span class="sso-info"><span class="sso-name">{{name}}</span>'
            '<span class="sso-level">{{level}}</span></span>'
            '<button class="sso-logout" onclick="SSO.__logout()">退出</button></div>'
        ),
        "css": (
            ".sso-pill{position:fixed;top:16px;right:16px;z-index:9999;display:flex;align-items:center;gap:10px;"
            "background:#fff;border:1px solid #e2e8f0;border-radius:999px;padding:5px 8px 5px 5px;"
            "box-shadow:0 4px 16px -4px rgba(15,23,42,.14);font-family:" + _FONT + ";}"
            ".sso-avatar{width:30px;height:30px;border-radius:50%;color:#fff;display:grid;place-items:center;font-weight:600;font-size:14px;flex-shrink:0;}"
            ".sso-info{display:flex;flex-direction:column;line-height:1.25;min-width:0;}"
            ".sso-name{font-size:13px;font-weight:600;color:#0f172a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}"
            ".sso-level{font-size:11px;color:#94a3b8;}"
            ".sso-logout{border:none;background:#f1f5f9;color:#64748b;border-radius:999px;padding:6px 13px;cursor:pointer;font-size:12px;font-weight:500;transition:all .15s;font-family:inherit;}"
            ".sso-logout:hover{background:#fef2f2;color:#dc2626;}"
        ),
    },
    {
        "code": "bar",
        "name": "顶条（随滚动）",
        "position": "scroll",
        "html": (
            '<div class="sso-bar"><span class="sso-left">{{avatar}}'
            '<span class="sso-info"><span class="sso-name">{{name}}</span>'
            '<span class="sso-level">{{level}}</span></span></span>'
            '<span class="sso-right">'
            '<button class="sso-top" onclick="SSO.__scrollTop()">回到顶部</button>'
            '<button class="sso-logout" onclick="SSO.__logout()">退出</button></span></div>'
        ),
        "css": (
            ".sso-bar{position:fixed;top:0;left:0;right:0;z-index:999;display:flex;align-items:center;justify-content:space-between;"
            "padding:8px 20px;background:#fff;border-bottom:1px solid #e2e8f0;box-shadow:0 1px 3px rgba(15,23,42,.05);font-family:" + _FONT + ";}"
            ".sso-left{display:flex;align-items:center;gap:10px;}"
            ".sso-right{display:flex;align-items:center;gap:8px;}"
            ".sso-avatar{width:30px;height:30px;border-radius:50%;color:#fff;display:grid;place-items:center;font-weight:600;font-size:14px;}"
            ".sso-info{display:flex;flex-direction:column;line-height:1.25;}"
            ".sso-name{font-size:13px;font-weight:600;color:#0f172a;}"
            ".sso-level{font-size:11px;color:#94a3b8;}"
            ".sso-top{border:none;background:#f1f5f9;color:#64748b;border-radius:8px;padding:6px 14px;cursor:pointer;font-size:12px;font-weight:500;transition:all .15s;font-family:inherit;}"
            ".sso-top:hover{background:#eff6ff;color:#2563eb;}"
            ".sso-logout{border:none;background:#f1f5f9;color:#64748b;border-radius:8px;padding:6px 14px;cursor:pointer;font-size:12px;font-weight:500;transition:all .15s;font-family:inherit;}"
            ".sso-logout:hover{background:#fef2f2;color:#dc2626;}"
        ),
    },
    {
        "code": "minimal",
        "name": "极简（仅退出）",
        "position": "fixed",
        "html": (
            '<div class="sso-mini">{{avatar}}'
            '<button class="sso-logout" onclick="SSO.__logout()">退出</button></div>'
        ),
        "css": (
            ".sso-mini{position:fixed;bottom:16px;right:16px;z-index:9999;display:flex;align-items:center;gap:6px;"
            "background:#fff;border:1px solid #e2e8f0;border-radius:999px;padding:4px;"
            "box-shadow:0 4px 14px -4px rgba(15,23,42,.14);font-family:" + _FONT + ";}"
            ".sso-avatar{width:32px;height:32px;border-radius:50%;color:#fff;display:grid;place-items:center;font-weight:600;font-size:14px;}"
            ".sso-logout{border:none;background:#f1f5f9;color:#64748b;border-radius:999px;padding:6px 13px;cursor:pointer;font-size:12px;font-weight:500;transition:all .15s;font-family:inherit;}"
            ".sso-logout:hover{background:#fef2f2;color:#dc2626;}"
        ),
    },
    {
        "code": "none",
        "name": "不显示（静默登录）",
        "position": "fixed",
        "html": "",
        "css": "",
    },
]


def seed_sso_styles(db: Session):
    """写入预设样式（不存在才创建，不覆盖用户对预设的修改）"""
    for s in PRESET_STYLES:
        exists = db.query(SsoStyle).filter(SsoStyle.code == s["code"]).first()
        if not exists:
            db.add(SsoStyle(code=s["code"], name=s["name"], is_preset=True, position=s["position"], html=s["html"], css=s["css"]))
    db.commit()
