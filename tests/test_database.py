"""数据库初始化与表结构测试。"""

import sqlite3

from swufe_plan_db.database import init_database, get_connection
from swufe_plan_db.config import DB_PATH, SCHEMA_PATH


def test_init_database(tmp_path):
    """测试数据库能初始化。"""
    db_file = tmp_path / "test.db"
    init_database(db_path=db_file, schema_path=SCHEMA_PATH)
    assert db_file.exists()


def test_tables_created(tmp_path):
    """测试所有表是否创建成功。"""
    db_file = tmp_path / "test.db"
    init_database(db_path=db_file, schema_path=SCHEMA_PATH)

    conn = sqlite3.connect(str(db_file))
    cur = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    tables = {row[0] for row in cur.fetchall()}
    conn.close()

    expected = {"college", "major", "course", "course_category", "major_course", "plan_source"}
    assert expected.issubset(tables), f"缺少表: {expected - tables}"


def test_foreign_keys(tmp_path):
    """测试外键约束正常工作。"""
    db_file = tmp_path / "test.db"
    init_database(db_path=db_file, schema_path=SCHEMA_PATH)

    conn = sqlite3.connect(str(db_file))
    conn.execute("PRAGMA foreign_keys = ON")

    # 插入不存在的 college_id 应该失败
    try:
        conn.execute(
            "INSERT INTO major (college_id, major_name) VALUES (999, '测试专业')"
        )
        # 如果没有报错则说明外键未生效
        conn.rollback()
        assert False, "外键约束未生效"
    except sqlite3.IntegrityError:
        pass  # 预期行为

    conn.close()
