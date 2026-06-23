"""演示所有查询功能。"""

from swufe_plan_db import queries
from swufe_plan_db.cli import _print_table


def main():
    print("=" * 60)
    print("西南财经大学培养方案数据库 — 查询演示")
    print("=" * 60)

    print("\n1. 查询「计算机科学与技术」专业的必修课列表\n")
    rows = queries.get_required_courses("计算机科学与技术")
    _print_table(rows)

    print("\n\n2. 查询「数据库」课程的学分学时信息\n")
    rows = queries.get_course_info("数据库")
    _print_table(rows)

    print("\n\n3. 查询「计算机科学与技术」专业的总学分要求\n")
    info = queries.get_major_total_credits("计算机科学与技术")
    if info:
        for k, v in info.items():
            print(f"  {k}: {v}")

    print("\n\n4. 查询开设「高等数学」课程的所有专业\n")
    rows = queries.get_majors_by_course("高等数学")
    _print_table(rows)

    print("\n\n5. 模糊搜索课程名称「数据」\n")
    rows = queries.search_courses("数据")
    _print_table(rows)

    print("\n\n6. 查询「计算机科学与技术学院」培养方案概览\n")
    rows = queries.get_college_overview("计算机科学与技术学院")
    _print_table(rows)

    print("\n\n7. 列出所有专业\n")
    rows = queries.list_majors()
    _print_table(rows)

    print("\n" + "=" * 60)
    print("演示完成。")


if __name__ == "__main__":
    main()
