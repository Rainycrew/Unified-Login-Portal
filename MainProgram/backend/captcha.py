# -*- coding: utf-8 -*-
"""图形验证码生成（Pillow）"""
import base64
import io
import random
import string
import uuid
from datetime import datetime, timedelta

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import settings
from .database import SessionLocal
from .models import Captcha

# 去除易混淆字符
_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"

# Windows 常见字体候选
_FONT_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/consola.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/verdana.ttf",
]


def _load_font(size: int):
    for path in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _generate_code(length: int = None) -> str:
    length = length or settings.CAPTCHA_LENGTH
    return "".join(random.choices(_ALPHABET, k=length))


def _render_image(code: str) -> bytes:
    W, H = 150, 50
    img = Image.new("RGB", (W, H), (247, 249, 252))
    draw = ImageDraw.Draw(img)

    # 干扰线
    for _ in range(6):
        x1, y1 = random.randint(0, W), random.randint(0, H)
        x2, y2 = random.randint(0, W), random.randint(0, H)
        color = tuple(random.randint(150, 210) for _ in range(3))
        draw.line((x1, y1, x2, y2), fill=color, width=1)

    # 噪点
    for _ in range(90):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        color = tuple(random.randint(150, 220) for _ in range(3))
        draw.point((x, y), fill=color)

    # 字符（逐个绘制，随机旋转/位移/颜色）
    font = _load_font(34)
    char_width = W // (len(code) + 1)
    for i, ch in enumerate(code):
        color = tuple(random.randint(20, 90) for _ in range(3))
        x = char_width * i + random.randint(6, 14)
        y = random.randint(2, 8)
        # 单个字符小图旋转后贴回，形成扭曲效果
        char_img = Image.new("RGBA", (40, 46), (0, 0, 0, 0))
        cd = ImageDraw.Draw(char_img)
        cd.text((4, 2), ch, font=font, fill=color + (255,))
        char_img = char_img.rotate(random.randint(-28, 28), expand=True, resample=Image.BICUBIC)
        img.paste(char_img, (x, y), char_img)

    img = img.filter(ImageFilter.SMOOTH)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def create_captcha() -> dict:
    """生成验证码，入库并返回 {captcha_id, image_base64}"""
    code = _generate_code()
    captcha_id = uuid.uuid4().hex
    expires = datetime.now() + timedelta(seconds=settings.CAPTCHA_EXPIRE_SECONDS)

    db = SessionLocal()
    try:
        db.add(Captcha(id=captcha_id, code=code, expires_at=expires))
        db.commit()
    finally:
        db.close()

    image_bytes = _render_image(code)
    b64 = base64.b64encode(image_bytes).decode("ascii")
    return {"captcha_id": captcha_id, "image": "data:image/png;base64," + b64}


def verify_captcha(captcha_id: str, user_input: str) -> bool:
    """校验图形验证码：匹配、未使用、未过期；成功则标记已使用"""
    if not captcha_id or not user_input:
        return False
    db = SessionLocal()
    try:
        captcha = db.get(Captcha, captcha_id)
        if not captcha or captcha.used:
            return False
        if datetime.now() > captcha.expires_at:
            return False
        if not hmac_compare(captcha.code, user_input.strip().upper()):
            return False
        captcha.used = True
        db.commit()
        return True
    finally:
        db.close()


def hmac_compare(a: str, b: str) -> bool:
    import hmac
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
