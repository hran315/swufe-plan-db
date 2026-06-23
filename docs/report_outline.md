# 报告大纲

## 报告信息

- **姓名**：（请填写）
- **学号**：（请填写）
- **题目**：题目三 — 培养方案数据库系统（子模块 A）

---

## 1. 问题描述

培养方案是高校教学管理的重要文件，记录了每个专业的课程设置、学分要求、开课顺序等信息。传统的培养方案通常以 PDF 或 Excel 形式发布，难以直接查询和分析。

本项目的目标是：将西南财经大学的培养方案数据进行结构化处理，设计并实现一个关系型数据库系统，支持对培养方案数据的高效查询。

## 2. 数据来源与选择范围

### 数据来源
- 西南财经大学教务处培养方案网页
- 当前版本使用基于真实培养方案格式构建的示例数据

### 选择范围
- **计算机科学与技术学院**：计算机科学与技术、软件工程、数据科学与大数据技术
- **经济学院**：经济学、金融学
- 共 2 个学院、5 个专业、24 门课程

**注意**：最终报告需说明选择此范围的原因，并说明最终数据是否来自真实培养方案。

## 3. 数据预处理步骤

1. **数据收集**：从教务处网页下载培养方案 Excel/CSV
2. **数据清洗**：
   - 去除空行空列
   - 标准化字段名称
   - 标准化课程类别（如 "通识教育选修" 统一为 "通识选修"）
   - 提取学分、学时等数值字段
3. **数据拆分**：
   - 将原始表格拆分为学院、专业、课程、课程类别、专业课程关联等维度表
4. **数据导入**：按依赖顺序导入 SQLite

## 4. 遇到的原始数据问题

- **格式不统一**：不同学院的培养方案 Excel 格式可能有差异
- **合并单元格**：Excel 中的合并单元格导致数据解析困难
- **类别命名不一致**：同一课程类别有不同写法
- **空值处理**：部分课程缺少学时或开课学期信息

## 5. 数据库 Schema 设计

共设计 6 张表：

| 表名 | 说明 |
|------|------|
| college | 学院表 |
| major | 专业表 |
| course | 课程表 |
| course_category | 课程类别表 |
| major_course | 专业课程关联表（多对多） |
| plan_source | 数据来源表 |

详细建表 SQL 见 `docs/schema.sql`。

## 6. ER 图说明

ER 图使用 Mermaid 描述，详见 `docs/er_diagram.md`。

核心关系：
- college → major（一对多）
- major ↔ course（多对多，通过 major_course）
- course_category → major_course（一对多）

## 7. 主键、外键与约束设计

| 表 | 主键 | 外键 | 约束 |
|----|------|------|------|
| college | college_id | — | college_name UNIQUE |
| major | major_id | college_id → college | — |
| course | course_id | — | course_code UNIQUE |
| course_category | category_id | — | category_name UNIQUE |
| major_course | id | major_id, course_id, category_id | UNIQUE(major_id, course_id) |
| plan_source | source_id | major_id → major | — |

## 8. 查询系统设计

### 架构
- 数据访问层：`database.py` 提供 SQLite 连接
- 查询层：`queries.py` 实现具体查询函数
- 展示层：`cli.py` 提供命令行界面

### 实现的查询功能
1. 查询某专业的必修课列表
2. 查询某门课程的学分学时信息
3. 查询某专业的总学分要求
4. 查询开设某门课程的所有专业
5. 关键词模糊搜索课程
6. 查询学院培养方案概览（额外功能）

## 9. 查询功能实现

每个查询函数封装在 `queries.py` 中，使用参数化查询防止 SQL 注入。
CLI 通过 `cli.py` 调用查询函数并以文本表格输出结果。

## 10. 系统测试

使用 pytest 编写测试，覆盖：
- 数据库初始化与表结构验证
- 外键约束测试
- 数据清洗函数测试
- 所有查询功能测试

运行 `uv run pytest` 执行全部测试。

## 11. 使用说明

```bash
# 初始化
uv run python -m swufe_plan_db.cli clean-data
uv run python -m swufe_plan_db.cli init-db
uv run python -m swufe_plan_db.cli import-data

# 查询
uv run python -m swufe_plan_db.cli required-courses "计算机科学与技术"
uv run python -m swufe_plan_db.cli search-course "数据库"
uv run python scripts/demo_queries.py
```

## 12. 总结与反思

### 完成情况
- 成功设计 6 张表的关系型数据库 Schema
- 实现数据清洗与导入流程
- 实现 6 个查询功能（超过要求的最低 4 个）
- 提供完整的 CLI 界面
- 编写了测试和文档

### 不足与改进方向
- 数据覆盖范围有限，仅覆盖 2 个学院
- 当前使用示例数据，需补充真实培养方案数据
- 未实现跨校对比功能
- 未实现自然语言查询接口
- 爬虫功能较为基础，需进一步适配网页结构
