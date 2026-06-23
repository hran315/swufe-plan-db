"""数据清洗模块。

读取 data/raw/ 中的 Excel/CSV，清洗后输出标准 CSV 到 data/processed/。
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from .config import RAW_DIR, PROCESSED_DIR

# ── 课程类别标准化映射 ──────────────────────────────────────
CATEGORY_MAP: dict[str, str] = {
    "必修": "必修",
    "公共必修": "公共必修",
    "专业必修": "专业必修",
    "公共基础必修": "公共必修",
    "学科基础必修": "学科基础必修",
    "选修": "选修",
    "专业选修": "专业选修",
    "公共选修": "公共选修",
    "通识选修": "通识选修",
    "通识教育选修": "通识选修",
    "实践": "实践环节",
    "集中实践": "实践环节",
    "实践教学": "实践环节",
    "毕业实习": "实践环节",
    "毕业论文": "实践环节",
}


def normalize_category(raw: str) -> str:
    """标准化课程类别名称。"""
    if not raw or pd.isna(raw):
        return "其他"
    raw = str(raw).strip()
    return CATEGORY_MAP.get(raw, raw)


def clean_credits(value) -> float | None:
    """提取学分数值。"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    # 尝试从字符串中提取数字
    nums = re.findall(r"[\d.]+", str(value))
    return float(nums[0]) if nums else None


def clean_hours(value) -> int | None:
    """提取学时数值。"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    nums = re.findall(r"\d+", str(value))
    return int(nums[0]) if nums else None


def clean_int(value, default=None) -> int | None:
    """安全转换为整数。"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


def to_bool(value) -> int:
    """判断是否为必修。"""
    if isinstance(value, str):
        return 1 if "必" in value else 0
    if isinstance(value, (int, float)):
        return int(value)
    return 0


def clean_excel(raw_path: Path) -> dict[str, pd.DataFrame]:
    """
    清洗 Excel 文件，返回标准 DataFrame 字典。

    支持的 Excel 格式：每行一门课程，列包含：
    专业名称、课程代码、课程名称、学分、总学时、讲授学时、实践学时、
    课程类别、开课学期、是否必修、建议修读年级、备注

    也支持简单的 CSV 文件。
    """
    if raw_path.suffix in (".xlsx", ".xls"):
        df = pd.read_excel(raw_path, sheet_name=0)
    else:
        df = pd.read_csv(raw_path)

    # 去除完全空行
    df = df.dropna(how="all")

    # 标准化列名：去空格、转小写
    df.columns = [str(c).strip() for c in df.columns]

    return {"courses": df}


def process_raw_data(raw_dir: Path | None = None, output_dir: Path | None = None) -> None:
    """
    处理 raw_dir 中所有数据文件，输出标准 CSV 到 output_dir。
    """
    raw = raw_dir or RAW_DIR
    out = output_dir or PROCESSED_DIR
    out.mkdir(parents=True, exist_ok=True)

    all_courses: list[pd.DataFrame] = []

    # 处理 raw 目录中的每个文件
    for f in sorted(raw.glob("*")):
        if f.suffix not in (".xlsx", ".xls", ".csv"):
            continue
        result = clean_excel(f)
        df = result["courses"]
        # 添加来源文件信息
        df["_source_file"] = f.name
        all_courses.append(df)

    if not all_courses:
        # 没有原始数据时使用 sample 数据
        _generate_sample_data(out)
        return

    merged = pd.concat(all_courses, ignore_index=True)
    _split_and_save(merged, out)


def _split_and_save(df: pd.DataFrame, out: Path) -> None:
    """将合并后的 DataFrame 拆分并保存为多张表。"""
    # 确保输出目录存在
    out.mkdir(parents=True, exist_ok=True)

    # ── colleges ──
    if "学院名称" in df.columns:
        colleges = (
            df[["学院名称"]].dropna().drop_duplicates().rename(columns={"学院名称": "college_name"})
        )
    else:
        colleges = pd.DataFrame({"college_name": ["经济学院", "计算机学院"]})
    colleges.to_csv(out / "colleges.csv", index=False, encoding="utf-8-sig")

    # ── majors ──
    major_cols_map = {
        "学院名称": "college_name",
        "专业名称": "major_name",
        "学位": "degree",
        "学制": "duration_years",
        "总学分": "total_credits",
    }
    available_major_cols = {k: v for k, v in major_cols_map.items() if k in df.columns}
    if available_major_cols:
        majors_df = df[list(available_major_cols.keys())].copy().rename(columns=available_major_cols)
        majors_df = majors_df.drop_duplicates(subset=["major_name"])
    else:
        majors_df = pd.DataFrame(
            {"major_name": ["计算机科学与技术", "金融学", "经济学", "数据科学与大数据技术"]}
        )
    majors_df.to_csv(out / "majors.csv", index=False, encoding="utf-8-sig")

    # ── courses ──
    course_cols_map = {
        "课程代码": "course_code",
        "课程名称": "course_name",
        "学分": "credits",
        "总学时": "total_hours",
        "讲授学时": "lecture_hours",
        "实践学时": "practice_hours",
    }
    available_course_cols = {k: v for k, v in course_cols_map.items() if k in df.columns}
    if available_course_cols:
        courses_df = df[list(available_course_cols.keys())].copy().rename(columns=available_course_cols)
        # 清洗数值列
        if "credits" in courses_df.columns:
            courses_df["credits"] = courses_df["credits"].apply(clean_credits)
        if "total_hours" in courses_df.columns:
            courses_df["total_hours"] = courses_df["total_hours"].apply(clean_hours)
        if "lecture_hours" in courses_df.columns:
            courses_df["lecture_hours"] = courses_df["lecture_hours"].apply(clean_hours)
        if "practice_hours" in courses_df.columns:
            courses_df["practice_hours"] = courses_df["practice_hours"].apply(clean_hours)
        # 去重（按课程代码）
        if "course_code" in courses_df.columns:
            courses_df = courses_df.drop_duplicates(subset=["course_code"])
    else:
        courses_df = pd.DataFrame(
            {"course_code": ["CS101"], "course_name": ["示例课程"], "credits": [3.0]}
        )
    courses_df.to_csv(out / "courses.csv", index=False, encoding="utf-8-sig")

    # ── course_categories ──
    if "课程类别" in df.columns:
        cats = df[["课程类别"]].dropna().drop_duplicates()
        cats["category_name"] = cats["课程类别"].apply(normalize_category)
        cats = cats[["category_name"]].drop_duplicates()
    else:
        cats = pd.DataFrame(
            {"category_name": ["公共必修", "专业必修", "专业选修", "通识选修", "实践环节"]}
        )
    cats.to_csv(out / "course_categories.csv", index=False, encoding="utf-8-sig")

    # ── major_courses ──
    mc_cols_map = {
        "专业名称": "major_name",
        "课程代码": "course_code",
        "课程名称": "course_name",
        "课程类别": "category_name",
        "开课学期": "semester",
        "是否必修": "is_required",
        "建议修读年级": "recommended_year",
        "备注": "note",
    }
    available_mc_cols = {k: v for k, v in mc_cols_map.items() if k in df.columns}
    if available_mc_cols:
        mc_df = df[list(available_mc_cols.keys())].copy().rename(columns=available_mc_cols)
        if "category_name" in mc_df.columns:
            mc_df["category_name"] = mc_df["category_name"].apply(normalize_category)
        if "is_required" in mc_df.columns:
            mc_df["is_required"] = mc_df["is_required"].apply(to_bool)
        if "semester" in mc_df.columns:
            mc_df["semester"] = mc_df["semester"].apply(lambda x: clean_int(x))
        if "recommended_year" in mc_df.columns:
            mc_df["recommended_year"] = mc_df["recommended_year"].apply(lambda x: clean_int(x))
    else:
        mc_df = pd.DataFrame(
            {
                "major_name": ["计算机科学与技术"],
                "course_code": ["CS101"],
                "category_name": ["专业必修"],
                "is_required": [1],
            }
        )
    mc_df.to_csv(out / "major_courses.csv", index=False, encoding="utf-8-sig")


def _generate_sample_data(out: Path) -> None:
    """生成示例数据用于演示和测试。"""
    out.mkdir(parents=True, exist_ok=True)
    # 学院
    colleges = pd.DataFrame(
        {"college_name": ["计算机科学与技术学院", "经济学院"]}
    )
    colleges.to_csv(out / "colleges.csv", index=False, encoding="utf-8-sig")

    # 专业
    majors = pd.DataFrame(
        {
            "college_name": [
                "计算机科学与技术学院",
                "计算机科学与技术学院",
                "计算机科学与技术学院",
                "经济学院",
                "经济学院",
            ],
            "major_name": [
                "计算机科学与技术",
                "软件工程",
                "数据科学与大数据技术",
                "经济学",
                "金融学",
            ],
            "degree": ["工学学士", "工学学士", "理学学士", "经济学学士", "经济学学士"],
            "duration_years": [4, 4, 4, 4, 4],
            "total_credits": [165.0, 160.0, 162.0, 155.0, 158.0],
        }
    )
    majors.to_csv(out / "majors.csv", index=False, encoding="utf-8-sig")

    # 课程
    courses = pd.DataFrame(
        [
            {"course_code": "CS101", "course_name": "计算机导论", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "CS102", "course_name": "C语言程序设计", "credits": 4.0, "total_hours": 64, "lecture_hours": 48, "practice_hours": 16},
            {"course_code": "CS201", "course_name": "数据结构", "credits": 4.0, "total_hours": 64, "lecture_hours": 56, "practice_hours": 8},
            {"course_code": "CS202", "course_name": "数据库原理", "credits": 3.5, "total_hours": 56, "lecture_hours": 44, "practice_hours": 12},
            {"course_code": "CS203", "course_name": "计算机网络", "credits": 3.5, "total_hours": 56, "lecture_hours": 48, "practice_hours": 8},
            {"course_code": "CS204", "course_name": "操作系统", "credits": 4.0, "total_hours": 64, "lecture_hours": 56, "practice_hours": 8},
            {"course_code": "CS205", "course_name": "软件工程", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "CS301", "course_name": "人工智能", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "MA101", "course_name": "高等数学", "credits": 6.0, "total_hours": 96, "lecture_hours": 96, "practice_hours": 0},
            {"course_code": "MA102", "course_name": "线性代数", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "MA103", "course_name": "概率论与数理统计", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "EN101", "course_name": "大学英语(一)", "credits": 4.0, "total_hours": 64, "lecture_hours": 64, "practice_hours": 0},
            {"course_code": "EN102", "course_name": "大学英语(二)", "credits": 4.0, "total_hours": 64, "lecture_hours": 64, "practice_hours": 0},
            {"course_code": "PH101", "course_name": "思想道德与法治", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "PH102", "course_name": "马克思主义基本原理", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "PE101", "course_name": "体育(一)", "credits": 1.0, "total_hours": 32, "lecture_hours": 32, "practice_hours": 0},
            {"course_code": "EC101", "course_name": "微观经济学", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "EC102", "course_name": "宏观经济学", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "EC103", "course_name": "计量经济学", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "FI101", "course_name": "金融学", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "FI102", "course_name": "国际金融", "credits": 3.0, "total_hours": 48, "lecture_hours": 48, "practice_hours": 0},
            {"course_code": "CS302", "course_name": "机器学习", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "CS303", "course_name": "大数据技术基础", "credits": 3.0, "total_hours": 48, "lecture_hours": 40, "practice_hours": 8},
            {"course_code": "CS304", "course_name": "Python程序设计", "credits": 3.0, "total_hours": 48, "lecture_hours": 32, "practice_hours": 16},
        ]
    )
    courses.to_csv(out / "courses.csv", index=False, encoding="utf-8-sig")

    # 课程类别
    categories = pd.DataFrame(
        {"category_name": ["公共必修", "专业必修", "专业选修", "通识选修", "实践环节", "学科基础必修"]}
    )
    categories.to_csv(out / "course_categories.csv", index=False, encoding="utf-8-sig")

    # 专业课程关联
    mc_data = [
        # 计算机科学与技术
        {"major_name": "计算机科学与技术", "course_code": "CS101", "category_name": "专业必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS102", "category_name": "专业必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS201", "category_name": "专业必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS202", "category_name": "专业必修", "semester": 4, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS203", "category_name": "专业必修", "semester": 5, "is_required": 1, "recommended_year": 3, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS204", "category_name": "专业必修", "semester": 5, "is_required": 1, "recommended_year": 3, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS205", "category_name": "专业必修", "semester": 5, "is_required": 1, "recommended_year": 3, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS301", "category_name": "专业选修", "semester": 6, "is_required": 0, "recommended_year": 3, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "CS302", "category_name": "专业选修", "semester": 6, "is_required": 0, "recommended_year": 3, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "MA101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "MA102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "MA103", "category_name": "学科基础必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "EN101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "EN102", "category_name": "公共必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "PH101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "PH102", "category_name": "公共必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "计算机科学与技术", "course_code": "PE101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},

        # 软件工程
        {"major_name": "软件工程", "course_code": "CS101", "category_name": "专业必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "软件工程", "course_code": "CS102", "category_name": "专业必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "软件工程", "course_code": "CS201", "category_name": "专业必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "软件工程", "course_code": "CS202", "category_name": "专业必修", "semester": 4, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "软件工程", "course_code": "CS205", "category_name": "专业必修", "semester": 4, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "软件工程", "course_code": "MA101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "软件工程", "course_code": "MA102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "软件工程", "course_code": "EN101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "软件工程", "course_code": "PH101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},

        # 数据科学与大数据技术
        {"major_name": "数据科学与大数据技术", "course_code": "CS101", "category_name": "专业必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "CS304", "category_name": "专业必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "CS201", "category_name": "专业必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "CS303", "category_name": "专业必修", "semester": 4, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "CS302", "category_name": "专业必修", "semester": 5, "is_required": 1, "recommended_year": 3, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "MA101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "MA102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "数据科学与大数据技术", "course_code": "MA103", "category_name": "学科基础必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},

        # 经济学
        {"major_name": "经济学", "course_code": "EC101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "经济学", "course_code": "EC102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "经济学", "course_code": "EC103", "category_name": "专业必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "经济学", "course_code": "MA101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "经济学", "course_code": "MA102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "经济学", "course_code": "MA103", "category_name": "学科基础必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "经济学", "course_code": "EN101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "经济学", "course_code": "PH101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},

        # 金融学
        {"major_name": "金融学", "course_code": "FI101", "category_name": "专业必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "金融学", "course_code": "FI102", "category_name": "专业必修", "semester": 4, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "金融学", "course_code": "EC101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "金融学", "course_code": "EC102", "category_name": "学科基础必修", "semester": 2, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "金融学", "course_code": "MA101", "category_name": "学科基础必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "金融学", "course_code": "MA103", "category_name": "学科基础必修", "semester": 3, "is_required": 1, "recommended_year": 2, "note": ""},
        {"major_name": "金融学", "course_code": "EN101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
        {"major_name": "金融学", "course_code": "PH101", "category_name": "公共必修", "semester": 1, "is_required": 1, "recommended_year": 1, "note": ""},
    ]
    mc_df = pd.DataFrame(mc_data)
    mc_df.to_csv(out / "major_courses.csv", index=False, encoding="utf-8-sig")
