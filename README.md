# 西南财经大学培养方案数据库系统

## 1. 项目简介

本项目是数据库课程期末 Project，基于西南财经大学公开培养方案数据，构建一个关系型数据库系统，实现培养方案数据的结构化存储、清洗入库和典型查询。

## 2. 项目目标

- 从西南财经大学培养方案数据中提取结构化信息
- 设计合理的关系型数据库 Schema
- 将清洗后的数据导入 SQLite 数据库
- 实现多个典型查询功能
- 提供 CLI 查询界面

## 3. 数据来源

- 西南财经大学教务处培养方案页面：https://jwc.swufe.edu.cn/
- 支持手动下载 Excel/CSV 放入 `data/raw/` 目录
- 当前版本使用系统内置的示例数据

## 4. 数据范围说明

**重要说明：**

- 本项目**只覆盖部分学院和部分专业**（计算机科学与技术学院 3 个专业 + 经济学院 2 个专业）
- **不包含上海财经大学数据**
- **不支持跨校对比功能**
- **不支持自然语言查询**
- 使用 **SQLite** 作为轻量级关系型数据库

### 当前覆盖的学院与专业

| 学院 | 专业 |
|------|------|
| 计算机科学与技术学院 | 计算机科学与技术、软件工程、数据科学与大数据技术 |
| 经济学院 | 经济学、金融学 |

## 5. 项目结构

```
swufe-plan-db/
├── README.md                     # 项目说明
├── pyproject.toml                # Python 项目配置
├── data/
│   ├── raw/                      # 原始数据（手动放入）
│   │   └── README.md
│   ├── processed/                # 清洗后的标准 CSV
│   └── swufe_plan.db             # SQLite 数据库
├── src/
│   └── swufe_plan_db/
│       ├── __init__.py
│       ├── config.py             # 路径配置
│       ├── crawler.py            # 网页爬虫（辅助）
│       ├── cleaner.py            # 数据清洗
│       ├── database.py           # 数据库连接与初始化
│       ├── importer.py           # 数据导入
│       ├── queries.py            # 查询功能
│       └── cli.py                # CLI 命令行界面
├── scripts/
│   ├── collect_data.py           # 数据收集脚本
│   ├── clean_data.py             # 数据清洗脚本
│   ├── init_db.py                # 数据库初始化脚本
│   ├── import_data.py            # 数据导入脚本
│   └── demo_queries.py           # 查询演示脚本
├── tests/
│   ├── test_cleaner.py           # 清洗模块测试
│   ├── test_database.py          # 数据库测试
│   └── test_queries.py           # 查询功能测试
└── docs/
    ├── report_outline.md         # 报告大纲
    ├── schema.sql                # 数据库建表 SQL
    ├── er_diagram.md             # ER 图（Mermaid）
    └── demo_sql.md               # SQL 查询示例
```

## 6. 环境配置

需要安装 Python 3.11+ 和 [uv](https://docs.astral.sh/uv/)。

```bash
# 安装 uv（如已安装可跳过）
pip install uv

# 安装项目依赖
cd swufe-plan-db
uv venv
uv pip install -e ".[dev]"
```

## 7. 原始数据放置方式

将手动下载的培养方案 Excel/CSV 文件放入 `data/raw/` 目录。

详细格式说明见 `data/raw/README.md`。

如无原始数据，系统将自动使用内置的示例数据。

## 8. 数据清洗命令

```bash
uv run python -m swufe_plan_db.cli clean-data
```

或使用脚本：

```bash
uv run python scripts/clean_data.py
```

清洗后的标准 CSV 文件输出到 `data/processed/`。

## 9. 数据库初始化命令

```bash
uv run python -m swufe_plan_db.cli init-db
```

## 10. 数据导入命令

```bash
uv run python -m swufe_plan_db.cli import-data
```

## 11. CLI 查询命令

```bash
# 列出所有学院
uv run python -m swufe_plan_db.cli list-colleges

# 列出所有专业
uv run python -m swufe_plan_db.cli list-majors

# 查询某专业的必修课列表
uv run python -m swufe_plan_db.cli required-courses "计算机科学与技术"

# 查询课程学分学时信息
uv run python -m swufe_plan_db.cli course-info "数据库"

# 查询某专业总学分
uv run python -m swufe_plan_db.cli major-credits "计算机科学与技术"

# 查询开设某课程的所有专业
uv run python -m swufe_plan_db.cli course-majors "高等数学"

# 模糊搜索课程
uv run python -m swufe_plan_db.cli search-course "数据"

# 查询学院培养方案概览
uv run python -m swufe_plan_db.cli college-overview "计算机科学与技术学院"
```

## 12. 示例输出

```
$ uv run python -m swufe_plan_db.cli required-courses "计算机科学与技术"

计算机科学与技术 的必修课列表：

course_code | course_name   | credits | total_hours | semester | recommended_year | category_name
------------+---------------+---------+-------------+----------+------------------+--------------
CS101       | 计算机导论    | 3.0     | 48          | 1        | 1                | 专业必修
...
```

## 13. 系统限制

1. **数据覆盖有限**：仅覆盖 2 个学院、5 个专业，非全校数据
2. **示例数据**：当前使用内置示例数据，最终需补充真实数据
3. **无 Web 界面**：仅提供 CLI 查询界面
4. **无跨校对比**：不包含上海财经大学数据
5. **无自然语言查询**：不支持自然语言转 SQL
6. **无用户认证**：不含登录注册功能
7. **数据更新**：需要手动重新运行清洗和导入流程来更新数据
