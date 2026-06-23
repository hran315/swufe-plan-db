"""查询功能测试。

使用临时数据库，导入示例数据后测试所有查询。
"""

import csv
from pathlib import Path

import pytest

from swufe_plan_db.database import init_database
from swufe_plan_db.importer import import_all
from swufe_plan_db.cleaner import process_raw_data, _generate_sample_data
from swufe_plan_db import queries
from swufe_plan_db.config import SCHEMA_PATH


@pytest.fixture(scope="module")
def setup_db(tmp_path_factory):
    """创建临时数据库并导入示例数据。"""
    tmpdir = tmp_path_factory.mktemp("dbtest")

    db_file = tmpdir / "test.db"

    # 先生成示例数据
    processed_dir = tmpdir / "processed"
    _generate_sample_data(processed_dir)

    # 初始化数据库
    init_database(db_path=db_file, schema_path=SCHEMA_PATH)

    # 导入数据
    import_all(processed_dir=processed_dir, db_path=db_file)

    # 替换全局 DB_PATH（通过 monkeypatch 无法在 module scope 使用，
    # 所以直接修改 config）
    import swufe_plan_db.config as config
    original = config.DB_PATH
    config.DB_PATH = db_file

    yield db_file

    config.DB_PATH = original


def test_get_required_courses(setup_db):
    """测试查询必修课。"""
    rows = queries.get_required_courses("计算机科学与技术")
    assert len(rows) > 0
    # 所有结果都应该是必修课
    assert all("必" in str(r.get("category_name", "")) or r.get("category_name") in ("学科基础必修",) for r in rows)
    # 应包含数据结构
    names = [r["course_name"] for r in rows]
    assert "数据结构" in names


def test_get_course_info(setup_db):
    """测试查询课程信息。"""
    rows = queries.get_course_info("数据库")
    assert len(rows) > 0
    assert rows[0]["course_name"] == "数据库原理"
    assert rows[0]["credits"] == 3.5


def test_get_major_total_credits(setup_db):
    """测试查询专业总学分。"""
    info = queries.get_major_total_credits("计算机科学与技术")
    assert info is not None
    assert info["major_name"] == "计算机科学与技术"
    assert info["total_credits"] == 165.0
    assert info["course_count"] > 0


def test_get_majors_by_course(setup_db):
    """测试查询开设某课程的所有专业。"""
    rows = queries.get_majors_by_course("高等数学")
    assert len(rows) >= 3  # 至少3个专业开设高等数学
    names = [r["major_name"] for r in rows]
    assert "计算机科学与技术" in names
    assert "经济学" in names


def test_search_courses(setup_db):
    """测试模糊搜索课程。"""
    rows = queries.search_courses("数据")
    assert len(rows) >= 2  # 至少包含数据结构、数据库原理、数据科学与大数据相关课程
    names = [r["course_name"] for r in rows]
    assert "数据结构" in names
    assert "数据库原理" in names


def test_get_college_overview(setup_db):
    """测试学院概览查询。"""
    rows = queries.get_college_overview("计算机科学与技术学院")
    assert len(rows) == 3  # 计算机学院有3个专业
    names = [r["major_name"] for r in rows]
    assert "计算机科学与技术" in names
    assert "软件工程" in names


def test_list_majors(setup_db):
    """测试列出所有专业。"""
    rows = queries.list_majors()
    assert len(rows) >= 5  # 至少5个专业


def test_list_colleges(setup_db):
    """测试列出所有学院。"""
    rows = queries.list_colleges()
    assert len(rows) >= 2
