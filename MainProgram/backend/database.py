# -*- coding: utf-8 -*-
"""数据库引擎与会话管理（SQLAlchemy）"""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import BASE_DIR, settings


def _resolve_db_url(url: str) -> str:
    """把相对 sqlite 路径解析为基于项目根目录的绝对路径"""
    if url.startswith("sqlite:///"):
        raw = url.replace("sqlite:///", "", 1)
        if raw and raw != ":memory:" and not Path(raw).is_absolute():
            return f"sqlite:///{(BASE_DIR / raw).as_posix()}"
    return url


_resolved_url = _resolve_db_url(settings.DATABASE_URL)
_is_sqlite = _resolved_url.startswith("sqlite")

engine = create_engine(
    _resolved_url,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

Base = declarative_base()


def get_db():
    """FastAPI 依赖：提供数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _migrate():
    """轻量迁移：给已存在的表补充新增列（SQLite ALTER TABLE）"""
    if not _is_sqlite:
        return
    with engine.begin() as conn:
        cols = [r[1] for r in conn.exec_driver_sql("PRAGMA table_info(users)")]
        if "name" not in cols:
            conn.exec_driver_sql("ALTER TABLE users ADD COLUMN name VARCHAR(50) DEFAULT ''")
        if "level" not in cols:
            conn.exec_driver_sql("ALTER TABLE users ADD COLUMN level INTEGER DEFAULT 1")

        acols = [r[1] for r in conn.exec_driver_sql("PRAGMA table_info(apps)")]
        if "min_level" not in acols:
            conn.exec_driver_sql("ALTER TABLE apps ADD COLUMN min_level INTEGER DEFAULT 1")
        if "description" not in acols:
            conn.exec_driver_sql("ALTER TABLE apps ADD COLUMN description VARCHAR(255) DEFAULT ''")
        if "ui_mode" not in acols:
            conn.exec_driver_sql("ALTER TABLE apps ADD COLUMN ui_mode VARCHAR(20) DEFAULT 'pill'")

        scols = [r[1] for r in conn.exec_driver_sql("PRAGMA table_info(sso_styles)")]
        if "position" not in scols:
            conn.exec_driver_sql("ALTER TABLE sso_styles ADD COLUMN position VARCHAR(20) DEFAULT 'fixed'")


def init_db():
    """建表 + 种子数据（幂等）"""
    from . import models  # noqa: F401  确保模型已注册
    from .seed import seed_demo_app, seed_email_templates, seed_sso_styles

    Base.metadata.create_all(bind=engine)
    _migrate()
    db = SessionLocal()
    try:
        seed_email_templates(db)
        seed_demo_app(db)
        seed_sso_styles(db)
    finally:
        db.close()
