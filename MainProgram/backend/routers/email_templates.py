# -*- coding: utf-8 -*-
"""邮件模板管理路由（管理员）：编辑标题/HTML、可视化预览"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import mailer, services
from ..database import get_db
from ..deps import get_current_admin
from ..models import EmailTemplate
from ..schemas import EmailTemplateCreate, EmailTemplateUpdate, PreviewRequest

router = APIRouter(prefix="/api/admin/email-templates", tags=["email-templates"])


def _template_out(t: EmailTemplate) -> dict:
    return {
        "id": t.id,
        "code": t.code,
        "name": t.name,
        "subject": t.subject,
        "html_body": t.html_body,
        "updated_at": t.updated_at.strftime("%Y-%m-%d %H:%M:%S") if t.updated_at else "",
    }


@router.get("")
def list_templates(_: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    templates = db.query(EmailTemplate).order_by(EmailTemplate.id).all()
    return {"ok": True, "templates": [_template_out(t) for t in templates]}


@router.get("/{template_id}")
def get_template(template_id: int, _: None = Depends(get_current_admin), db: Session = Depends(get_db)):
    t = db.get(EmailTemplate, template_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    return {"ok": True, "template": _template_out(t)}


@router.put("/{template_id}")
def update_template(
    template_id: int,
    body: EmailTemplateUpdate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    t = db.get(EmailTemplate, template_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    t.subject = body.subject
    t.html_body = body.html_body
    t.updated_at = datetime.now()
    db.commit()
    return {"ok": True, "message": "模板已保存", "template": _template_out(t)}


@router.post("")
def create_template(
    body: EmailTemplateCreate,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if db.query(EmailTemplate).filter(EmailTemplate.code == body.code).first():
        raise HTTPException(status_code=400, detail="模板标识已存在")
    t = EmailTemplate(
        code=body.code, name=body.name, subject=body.subject, html_body=body.html_body
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return {"ok": True, "message": "模板已创建", "template": _template_out(t)}


@router.post("/{template_id}/preview")
def preview_template(
    template_id: int,
    _: None = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    t = db.get(EmailTemplate, template_id)
    if not t:
        raise HTTPException(status_code=404, detail="模板不存在")
    ctx = services.build_mail_context(code="123456", username="示例用户")
    subject = mailer.render_template_safely(t.subject, ctx)
    html = mailer.render_template_safely(t.html_body, ctx)
    return {"ok": True, "subject": subject, "html": html}


@router.post("/preview")
def preview_raw(body: PreviewRequest, _: None = Depends(get_current_admin)):
    """实时预览任意 HTML（编辑时用，不落库）"""
    ctx = services.build_mail_context(code="123456", username="示例用户")
    subject = mailer.render_template_safely(body.subject, ctx)
    html = mailer.render_template_safely(body.html_body, ctx)
    return {"ok": True, "subject": subject, "html": html}
