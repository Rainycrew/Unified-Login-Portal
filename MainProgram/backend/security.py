# -*- coding: utf-8 -*-
"""安全模块：密码哈希（PBKDF2-SHA256）、签名会话令牌、哈希工具"""
import hashlib
import hmac
import secrets

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from .config import settings

# 密码哈希算法参数
_PBKDF2_ITERATIONS = 200_000
_ALGO = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """使用 PBKDF2-SHA256 + 随机盐 哈希密码，返回带参数的存储串"""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), _PBKDF2_ITERATIONS)
    return f"{_ALGO}${_PBKDF2_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, hashed: str) -> bool:
    """校验密码（恒时比较，防时序攻击）"""
    try:
        algo, iterations, salt, digest = hashed.split("$", 3)
        if algo != _ALGO:
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations))
        return hmac.compare_digest(dk.hex(), digest)
    except (ValueError, TypeError):
        return False


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_random_password(length: int = 12) -> str:
    """生成随机强密码（用于管理员重置账号）"""
    alphabet = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789@#$%"
    return "".join(secrets.choice(alphabet) for _ in range(length))


# ---------------------------------------------------------------------------
# 签名会话令牌（itsdangerous，带时效）
# ---------------------------------------------------------------------------
class SessionManager:
    def __init__(self, salt: str, max_age_days: int):
        self._ser = URLSafeTimedSerializer(settings.SECRET_KEY, salt=salt)
        self._max_age = max_age_days * 24 * 3600

    def create(self, payload: dict) -> str:
        return self._ser.dumps(payload)

    def load(self, token: str) -> dict | None:
        try:
            return self._ser.loads(token, max_age=self._max_age)
        except (BadSignature, SignatureExpired):
            return None


user_session = SessionManager("user-session", settings.SESSION_DAYS)
admin_session = SessionManager("admin-session", settings.ADMIN_SESSION_DAYS)
