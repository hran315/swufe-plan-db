"""数据库连接与初始化。"""

import sqlite3
from pathlib import Path

from .config import DB_PATH, SCHEMA_PATH


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """返回 SQLite 连接，启用外键约束。"""
    path = str(db_path) if db_path else str(DB_PATH)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_database(db_path: Path | str | None = None, schema_path: Path | str | None = None) -> None:
    """根据 schema.sql 初始化数据库（如已存在则先删除）。"""
    path = Path(db_path) if db_path else DB_PATH
    schema = Path(schema_path) if schema_path else SCHEMA_PATH

    # 删除旧数据库
    if path.exists():
        path.unlink()

    # 确保父目录存在
    path.parent.mkdir(parents=True, exist_ok=True)

    # 读取并执行 schema
    sql = schema.read_text(encoding="utf-8")
    conn = sqlite3.connect(str(path))
    conn.executescript(sql)
    conn.commit()
    conn.close()
