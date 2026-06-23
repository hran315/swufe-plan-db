"""命令行接口。"""

from __future__ import annotations

import sys

from . import queries
from .cleaner import process_raw_data
from .database import init_database
from .importer import import_all


def _print_table(rows: list[dict]) -> None:
    """简单文本表格输出。"""
    if not rows:
        print("（无结果）")
        return
    headers = list(rows[0].keys())
    # 计算列宽
    widths = []
    for h in headers:
        w = max(len(str(h)), max(len(str(r.get(h, ""))) for r in rows))
        widths.append(w)
    # 表头
    header_line = " | ".join(str(h).ljust(w) for h, w in zip(headers, widths))
    print(header_line)
    print("-+-".join("-" * w for w in widths))
    # 数据行
    for r in rows:
        line = " | ".join(str(r.get(h, "")).ljust(w) for h, w in zip(headers, widths))
        print(line)


def cmd_init_db() -> None:
    print("正在初始化数据库...")
    init_database()
    print("数据库初始化完成。")


def cmd_clean_data() -> None:
    print("正在清洗数据...")
    process_raw_data()
    print("数据清洗完成，输出至 data/processed/。")


def cmd_import_data() -> None:
    print("正在导入数据...")
    import_all()
    print("数据导入完成。")


def cmd_list_majors() -> None:
    rows = queries.list_majors()
    _print_table(rows)


def cmd_list_colleges() -> None:
    rows = queries.list_colleges()
    _print_table(rows)


def cmd_required_courses(major_name: str) -> None:
    rows = queries.get_required_courses(major_name)
    print(f"\n{major_name} 的必修课列表：\n")
    _print_table(rows)


def cmd_course_info(keyword: str) -> None:
    rows = queries.get_course_info(keyword)
    print(f"\n包含「{keyword}」的课程信息：\n")
    _print_table(rows)


def cmd_major_credits(major_name: str) -> None:
    row = queries.get_major_total_credits(major_name)
    if row:
        print(f"\n{major_name} 的学分信息：")
        print(f"  学位类型:   {row.get('degree', 'N/A')}")
        print(f"  学制:       {row.get('duration_years', 'N/A')} 年")
        print(f"  总学分要求: {row.get('total_credits', 'N/A')}")
        print(f"  课程门数:   {row.get('course_count', 0)}")
        print(f"  课程总学分: {row.get('sum_course_credits', 'N/A')}")
    else:
        print(f"未找到专业「{major_name}」")


def cmd_course_majors(keyword: str) -> None:
    rows = queries.get_majors_by_course(keyword)
    print(f"\n开设包含「{keyword}」课程的所有专业：\n")
    _print_table(rows)


def cmd_search_course(keyword: str) -> None:
    rows = queries.search_courses(keyword)
    print(f"\n搜索「{keyword}」的课程结果：\n")
    _print_table(rows)


def cmd_college_overview(college_name: str) -> None:
    rows = queries.get_college_overview(college_name)
    print(f"\n{college_name} 培养方案概览：\n")
    _print_table(rows)


USAGE = """\
西南财经大学培养方案数据库系统 CLI

用法:
    python -m swufe_plan_db.cli <command> [args]

命令:
    init-db                        初始化数据库
    clean-data                     清洗原始数据
    import-data                    导入处理后数据到数据库
    list-majors                    列出所有专业
    list-colleges                  列出所有学院
    required-courses <专业名>       查询某专业的必修课
    course-info <关键词>            查询课程学分学时信息
    major-credits <专业名>          查询某专业总学分
    course-majors <关键词>          查询开设某课程的所有专业
    search-course <关键词>          模糊搜索课程
    college-overview <学院名>       查询学院培养方案概览
"""


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print(USAGE)
        return

    cmd = args[0]

    dispatch = {
        "init-db": lambda: cmd_init_db(),
        "clean-data": lambda: cmd_clean_data(),
        "import-data": lambda: cmd_import_data(),
        "list-majors": lambda: cmd_list_majors(),
        "list-colleges": lambda: cmd_list_colleges(),
    }

    if cmd in dispatch:
        dispatch[cmd]()
    elif cmd == "required-courses" and len(args) > 1:
        cmd_required_courses(args[1])
    elif cmd == "course-info" and len(args) > 1:
        cmd_course_info(args[1])
    elif cmd == "major-credits" and len(args) > 1:
        cmd_major_credits(args[1])
    elif cmd == "course-majors" and len(args) > 1:
        cmd_course_majors(args[1])
    elif cmd == "search-course" and len(args) > 1:
        cmd_search_course(args[1])
    elif cmd == "college-overview" and len(args) > 1:
        cmd_college_overview(args[1])
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
