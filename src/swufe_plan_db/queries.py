"""查询模块：实现典型培养方案查询功能。"""

from __future__ import annotations

from .database import get_connection


def get_required_courses(major_name: str) -> list[dict]:
    """查询某专业的必修课列表。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT c.course_code, c.course_name, c.credits, c.total_hours,
               mc.semester, mc.recommended_year, cat.category_name
        FROM major_course mc
        JOIN major m   ON mc.major_id = m.major_id
        JOIN course c   ON mc.course_id = c.course_id
        LEFT JOIN course_category cat ON mc.category_id = cat.category_id
        WHERE m.major_name = ? AND mc.is_required = 1
        ORDER BY mc.semester
        """,
        (major_name,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_course_info(course_keyword: str) -> list[dict]:
    """查询课程学分、学时信息（关键词模糊匹配）。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT course_code, course_name, credits, total_hours, lecture_hours, practice_hours
        FROM course
        WHERE course_name LIKE ?
        ORDER BY course_code
        """,
        (f"%{course_keyword}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_major_total_credits(major_name: str) -> dict | None:
    """查询某专业的总学分要求。"""
    conn = get_connection()
    row = conn.execute(
        """
        SELECT m.major_name, m.degree, m.duration_years, m.total_credits,
               COUNT(mc.course_id) AS course_count,
               SUM(c.credits) AS sum_course_credits
        FROM major m
        LEFT JOIN major_course mc ON m.major_id = mc.major_id
        LEFT JOIN course c ON mc.course_id = c.course_id
        WHERE m.major_name = ?
        GROUP BY m.major_id
        """,
        (major_name,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_majors_by_course(course_keyword: str) -> list[dict]:
    """查询开设某门课程的所有专业。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT DISTINCT m.major_name, co.college_name,
               c.course_code, c.course_name, mc.semester, mc.is_required
        FROM major_course mc
        JOIN course c  ON mc.course_id = c.course_id
        JOIN major m   ON mc.major_id = m.major_id
        JOIN college co ON m.college_id = co.college_id
        WHERE c.course_name LIKE ?
        ORDER BY co.college_name, m.major_name
        """,
        (f"%{course_keyword}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_courses(keyword: str) -> list[dict]:
    """关键词模糊搜索课程名称。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT course_code, course_name, credits, total_hours
        FROM course
        WHERE course_name LIKE ?
        ORDER BY course_code
        """,
        (f"%{keyword}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_college_overview(college_name: str) -> list[dict]:
    """查询某学院下所有专业的培养方案概览。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT co.college_name, m.major_name, m.degree, m.duration_years,
               m.total_credits,
               COUNT(mc.course_id) AS course_count,
               SUM(CASE WHEN mc.is_required = 1 THEN 1 ELSE 0 END) AS required_count,
               SUM(CASE WHEN mc.is_required = 0 THEN 1 ELSE 0 END) AS elective_count
        FROM college co
        JOIN major m          ON co.college_id = m.college_id
        LEFT JOIN major_course mc ON m.major_id = mc.major_id
        WHERE co.college_name = ?
        GROUP BY m.major_id
        ORDER BY m.major_name
        """,
        (college_name,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_majors() -> list[dict]:
    """列出所有专业。"""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT m.major_name, co.college_name, m.degree, m.total_credits
        FROM major m
        JOIN college co ON m.college_id = co.college_id
        ORDER BY co.college_name, m.major_name
        """,
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_colleges() -> list[dict]:
    """列出所有学院。"""
    conn = get_connection()
    rows = conn.execute("SELECT college_name FROM college ORDER BY college_name").fetchall()
    conn.close()
    return [dict(r) for r in rows]
