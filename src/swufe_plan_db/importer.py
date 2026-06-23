"""数据导入模块：将 data/processed/ 中的 CSV 导入 SQLite。"""

from __future__ import annotations

import csv
from pathlib import Path

from .config import PROCESSED_DIR, DB_PATH
from .database import get_connection


def _read_csv(path: Path) -> list[dict]:
    """读取 CSV 文件（兼容 utf-8-sig）。"""
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def import_colleges(conn, data: list[dict]) -> None:
    for row in data:
        conn.execute(
            "INSERT OR IGNORE INTO college (college_name) VALUES (?)",
            (row["college_name"],),
        )
    conn.commit()


def import_majors(conn, data: list[dict]) -> None:
    for row in data:
        # 通过 college_name 查找 college_id
        cur = conn.execute(
            "SELECT college_id FROM college WHERE college_name = ?",
            (row.get("college_name", ""),),
        )
        result = cur.fetchone()
        college_id = result[0] if result else None

        conn.execute(
            """INSERT OR IGNORE INTO major
               (college_id, major_name, degree, duration_years, total_credits)
               VALUES (?, ?, ?, ?, ?)""",
            (
                college_id,
                row["major_name"],
                row.get("degree"),
                int(row["duration_years"]) if row.get("duration_years") else 4,
                float(row["total_credits"]) if row.get("total_credits") else None,
            ),
        )
    conn.commit()


def import_courses(conn, data: list[dict]) -> None:
    for row in data:
        conn.execute(
            """INSERT OR IGNORE INTO course
               (course_code, course_name, credits, total_hours, lecture_hours, practice_hours)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                row.get("course_code"),
                row.get("course_name"),
                float(row["credits"]) if row.get("credits") else None,
                int(row["total_hours"]) if row.get("total_hours") else None,
                int(row["lecture_hours"]) if row.get("lecture_hours") else None,
                int(row["practice_hours"]) if row.get("practice_hours") else None,
            ),
        )
    conn.commit()


def import_categories(conn, data: list[dict]) -> None:
    for row in data:
        conn.execute(
            "INSERT OR IGNORE INTO course_category (category_name) VALUES (?)",
            (row["category_name"],),
        )
    conn.commit()


def import_major_courses(conn, data: list[dict]) -> None:
    for row in data:
        # 查 major_id
        cur = conn.execute(
            "SELECT major_id FROM major WHERE major_name = ?",
            (row.get("major_name", ""),),
        )
        major_result = cur.fetchone()
        if not major_result:
            continue
        major_id = major_result[0]

        # 查 course_id（优先用 code，否则用 name）
        course_id = None
        if row.get("course_code"):
            cur = conn.execute(
                "SELECT course_id FROM course WHERE course_code = ?",
                (row["course_code"],),
            )
            course_result = cur.fetchone()
            if course_result:
                course_id = course_result[0]

        if not course_id and row.get("course_name"):
            cur = conn.execute(
                "SELECT course_id FROM course WHERE course_name = ?",
                (row["course_name"],),
            )
            course_result = cur.fetchone()
            if course_result:
                course_id = course_result[0]

        if not course_id:
            continue

        # 查 category_id
        category_id = None
        if row.get("category_name"):
            cur = conn.execute(
                "SELECT category_id FROM course_category WHERE category_name = ?",
                (row["category_name"],),
            )
            cat_result = cur.fetchone()
            if cat_result:
                category_id = cat_result[0]

        # 判断必修
        is_required = 1
        if row.get("is_required") is not None:
            try:
                is_required = int(row["is_required"])
            except (ValueError, TypeError):
                is_required = 0 if "选" in str(row.get("is_required", "")) else 1

        semester = None
        if row.get("semester"):
            try:
                semester = int(float(row["semester"]))
            except (ValueError, TypeError):
                pass

        recommended_year = None
        if row.get("recommended_year"):
            try:
                recommended_year = int(float(row["recommended_year"]))
            except (ValueError, TypeError):
                pass

        conn.execute(
            """INSERT OR IGNORE INTO major_course
               (major_id, course_id, category_id, semester, is_required, recommended_year, note)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (major_id, course_id, category_id, semester, is_required, recommended_year, row.get("note", "")),
        )
    conn.commit()


def import_all(processed_dir: Path | None = None, db_path: Path | str | None = None) -> None:
    """将 processed 目录中的所有 CSV 导入数据库。"""
    pdir = processed_dir or PROCESSED_DIR
    conn = get_connection(db_path)

    # 按依赖顺序导入
    if (pdir / "colleges.csv").exists():
        import_colleges(conn, _read_csv(pdir / "colleges.csv"))

    if (pdir / "majors.csv").exists():
        import_majors(conn, _read_csv(pdir / "majors.csv"))

    if (pdir / "courses.csv").exists():
        import_courses(conn, _read_csv(pdir / "courses.csv"))

    if (pdir / "course_categories.csv").exists():
        import_categories(conn, _read_csv(pdir / "course_categories.csv"))

    if (pdir / "major_courses.csv").exists():
        import_major_courses(conn, _read_csv(pdir / "major_courses.csv"))

    conn.close()
