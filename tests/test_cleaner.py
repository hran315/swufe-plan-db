"""数据清洗测试。"""

import pandas as pd

from swufe_plan_db.cleaner import (
    normalize_category,
    clean_credits,
    clean_hours,
    clean_int,
    to_bool,
)


def test_normalize_category():
    assert normalize_category("必修") == "必修"
    assert normalize_category("专业必修") == "专业必修"
    assert normalize_category("通识教育选修") == "通识选修"
    assert normalize_category("") == "其他"
    assert normalize_category(None) == "其他"


def test_clean_credits():
    assert clean_credits(3.0) == 3.0
    assert clean_credits(3) == 3.0
    assert clean_credits("3.5") == 3.5
    assert clean_credits("3学分") == 3.0
    assert clean_credits(None) is None


def test_clean_hours():
    assert clean_hours(48) == 48
    assert clean_hours(48.0) == 48
    assert clean_hours("48学时") == 48
    assert clean_hours(None) is None


def test_clean_int():
    assert clean_int(3) == 3
    assert clean_int("3") == 3
    assert clean_int(3.0) == 3
    assert clean_int(None, default=0) == 0
    assert clean_int("abc", default=-1) == -1


def test_to_bool():
    assert to_bool("必修") == 1
    assert to_bool("选修") == 0
    assert to_bool(1) == 1
    assert to_bool(0) == 0
