const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel,
  BorderStyle, WidthType, ShadingType, VerticalAlign, PageNumber, PageBreak,
  TableOfContents
} = require("docx");

// ── Helpers ──────────────────────────────────────────────
const tblBorder = { style: BorderStyle.SINGLE, size: 1, color: "999999" };
const cellB = { top: tblBorder, bottom: tblBorder, left: tblBorder, right: tblBorder };

function H(text, level) {
  return new Paragraph({ heading: level, children: [new TextRun(text)] });
}
function P(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120, line: 360 },
    indent: opts.noIndent ? {} : { firstLine: 480 },
    children: [new TextRun({ text, size: 24, font: "SimSun" })]
  });
}
function Pbold(text) {
  return new Paragraph({
    spacing: { after: 80 },
    children: [new TextRun({ text, bold: true, size: 24, font: "SimHei" })]
  });
}
function Code(text) {
  return new Paragraph({
    spacing: { after: 60 },
    indent: { left: 360 },
    children: [new TextRun({ text, size: 20, font: "Consolas" })]
  });
}
function makeCell(text, opts = {}) {
  return new TableCell({
    borders: cellB,
    width: { size: opts.width || 2340, type: WidthType.DXA },
    shading: opts.header ? { fill: "D5E8F0", type: ShadingType.CLEAR } : undefined,
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      alignment: opts.center ? AlignmentType.CENTER : AlignmentType.LEFT,
      children: [new TextRun({ text: String(text), bold: !!opts.header, size: 22, font: "SimSun" })]
    })]
  });
}
function makeRow(cells, isHeader = false, widths) {
  return new TableRow({
    tableHeader: isHeader,
    children: cells.map((c, i) => makeCell(c, { header: isHeader, center: isHeader, width: widths ? widths[i] : undefined }))
  });
}

// ── Document ─────────────────────────────────────────────
const doc = new Document({
  styles: {
    default: { document: { run: { font: "SimSun", size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, color: "000000", font: "SimHei" },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, color: "000000", font: "SimHei" },
        paragraph: { spacing: { before: 240, after: 160 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, color: "333333", font: "SimHei" },
        paragraph: { spacing: { before: 200, after: 120 }, outlineLevel: 2 } },
    ]
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "num1", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "num2", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "num3", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  sections: [
    // ── Cover Page ──
    {
      properties: {
        page: { margin: { top: 1800, right: 1440, bottom: 1440, left: 1440 } }
      },
      children: [
        new Paragraph({ spacing: { before: 3000 } }),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { after: 600 },
          children: [new TextRun({ text: "数据库课程期末项目报告", size: 52, bold: true, font: "SimHei" })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { after: 200 },
          children: [new TextRun({ text: "——西南财经大学培养方案数据库系统", size: 36, font: "SimHei" })]
        }),
        new Paragraph({ spacing: { before: 1200 } }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 200 },
          children: [new TextRun({ text: "题目三：培养方案数据库系统（子模块 A）", size: 28, font: "SimSun" })]
        }),
        new Paragraph({ spacing: { before: 800 } }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 120 },
          children: [new TextRun({ text: "姓        名：赵颢然", size: 28, font: "SimSun" })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 120 },
          children: [new TextRun({ text: "学        号：42411034", size: 28, font: "SimSun" })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 120 },
          children: [new TextRun({ text: "2026 年 6 月", size: 28, font: "SimSun" })]
        }),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },
    // ── TOC ──
    {
      properties: { page: { margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
      children: [
        H("目  录", HeadingLevel.HEADING_1),
        new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-3" }),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },
    // ── Body ──
    {
      properties: {
        page: { margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
      },
      headers: {
        default: new Header({ children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({ text: "西南财经大学培养方案数据库系统", size: 18, font: "SimSun", color: "888888" })]
        })] })
      },
      footers: {
        default: new Footer({ children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({ text: "- ", size: 20 }), new TextRun({ children: [PageNumber.CURRENT], size: 20 }), new TextRun({ text: " -", size: 20 })]
        })] })
      },
      children: [
        // ═══ 1 问题描述 ═══
        H("1  问题描述", HeadingLevel.HEADING_1),
        P("培养方案是高校教学管理的核心文件，记录了每个专业的培养目标、课程设置、学分要求、开课顺序等关键信息。西南财经大学的培养方案通常以 Excel 或 PDF 格式发布在教务处网站，属于典型的半结构化数据，存在格式不统一、难以直接查询和分析的问题。"),
        P("本项目的目标是：从西南财经大学培养方案中提取结构化数据，设计并实现一个基于 SQLite 的关系型数据库系统，支持对培养方案数据的高效存储、管理和查询。具体包括：（1）数据的采集与清洗；（2）关系型数据库 Schema 设计；（3）多个典型查询功能的实现；（4）命令行查询界面（CLI）的开发。"),
        P("本项目选择了子模块 A（西南财经大学培养方案数据库），不包含子模块 B（上海财经大学跨校对比和自然语言查询接口）。"),

        // ═══ 2 数据来源与选择范围 ═══
        H("2  数据来源与选择范围", HeadingLevel.HEADING_1),
        H("2.1  数据来源", HeadingLevel.HEADING_2),
        P("数据来源为西南财经大学教务处培养方案网页（https://jwc.swufe.edu.cn/）。由于实际网页结构复杂且可能需要校园网访问，本项目采用基于真实培养方案格式构建的示例数据进行系统开发与测试。系统支持通过手动下载 Excel/CSV 文件放入 data/raw/ 目录来导入真实数据。"),
        H("2.2  选择范围", HeadingLevel.HEADING_2),
        P("考虑到工作量和系统复杂度的平衡，本项目选择以下学院和专业作为数据覆盖范围："),
        new Table({
          columnWidths: [3120, 6240],
          rows: [
            makeRow(["学院", "专业"], true, [3120, 6240]),
            makeRow(["计算机科学与技术学院", "计算机科学与技术、软件工程、数据科学与大数据技术"], false, [3120, 6240]),
            makeRow(["经济学院", "经济学、金融学"], false, [3120, 6240]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        P("共计 2 个学院、5 个专业、24 门课程，形成了足够展示数据库系统功能的培养方案数据集。"),

        // ═══ 3 数据预处理 ═══
        H("3  数据预处理", HeadingLevel.HEADING_1),
        H("3.1  预处理流程", HeadingLevel.HEADING_2),
        P("数据预处理分为以下步骤："),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "数据收集：从教务处网页下载培养方案 Excel/CSV 文件，放入 data/raw/ 目录。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "数据清洗：使用 pandas 读取原始文件，去除空行空列，标准化字段名称。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "类别标准化：将课程类别映射到统一名称（如 \"通识教育选修\" 标准化为 \"通识选修\"）。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "数值提取：从文本中提取学分、学时等数值字段。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "数据拆分：将原始表格拆分为学院、专业、课程、课程类别、专业课程关联等维度表。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num1", level: 0 }, children: [new TextRun({ text: "数据导入：按依赖顺序导入 SQLite 数据库。", size: 24, font: "SimSun" })] }),
        H("3.2  遇到的数据问题", HeadingLevel.HEADING_2),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "格式不统一：不同学院的培养方案 Excel 格式可能存在差异，列名和排列顺序不一致。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "合并单元格：Excel 中大量使用合并单元格，导致 pandas 读取时出现空值。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "类别命名不一致：同一课程类别存在多种写法，如 \"通识教育选修\" 与 \"通识选修\"。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "空值处理：部分课程缺少学时信息或开课学期数据。", size: 24, font: "SimSun" })] }),

        // ═══ 4 数据库设计 ═══
        H("4  数据库 Schema 设计", HeadingLevel.HEADING_1),
        P("本系统设计了 6 张关系表，涵盖学院、专业、课程、课程类别、专业课程关联和数据来源等信息。数据库使用 SQLite 作为存储引擎。"),
        H("4.1  ER 图", HeadingLevel.HEADING_2),
        P("实体关系如下图所示（使用 Mermaid 语法描述），核心关系包括：学院与专业的一对多关系、专业与课程的多对多关系（通过 major_course 关联表实现）、课程类别与专业课程的分类关系。"),
        Code("COLLEGE ||--o{ MAJOR : \"包含\""),
        Code("MAJOR ||--o{ MAJOR_COURSE : \"开设\""),
        Code("COURSE ||--o{ MAJOR_COURSE : \"属于\""),
        Code("COURSE_CATEGORY ||--o{ MAJOR_COURSE : \"分类\""),
        Code("MAJOR ||--o{ PLAN_SOURCE : \"来源\""),
        H("4.2  表结构说明", HeadingLevel.HEADING_2),
        P("以下为各表的字段设计及说明：", { noIndent: true }),
        Pbold("表 1  college（学院表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["college_id", "INTEGER", "PRIMARY KEY", "学院ID（自增）"], false, [2340, 2340, 2340, 2340]),
            makeRow(["college_name", "TEXT", "NOT NULL UNIQUE", "学院名称"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        Pbold("表 2  major（专业表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["major_id", "INTEGER", "PRIMARY KEY", "专业ID（自增）"], false, [2340, 2340, 2340, 2340]),
            makeRow(["college_id", "INTEGER", "FK → college", "所属学院ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["major_name", "TEXT", "NOT NULL", "专业名称"], false, [2340, 2340, 2340, 2340]),
            makeRow(["degree", "TEXT", "—", "学位类型"], false, [2340, 2340, 2340, 2340]),
            makeRow(["duration_years", "INTEGER", "DEFAULT 4", "学制年数"], false, [2340, 2340, 2340, 2340]),
            makeRow(["total_credits", "REAL", "—", "总学分要求"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        Pbold("表 3  course（课程表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["course_id", "INTEGER", "PRIMARY KEY", "课程ID（自增）"], false, [2340, 2340, 2340, 2340]),
            makeRow(["course_code", "TEXT", "UNIQUE", "课程代码"], false, [2340, 2340, 2340, 2340]),
            makeRow(["course_name", "TEXT", "NOT NULL", "课程名称"], false, [2340, 2340, 2340, 2340]),
            makeRow(["credits", "REAL", "—", "学分数"], false, [2340, 2340, 2340, 2340]),
            makeRow(["total_hours", "INTEGER", "—", "总学时"], false, [2340, 2340, 2340, 2340]),
            makeRow(["lecture_hours", "INTEGER", "—", "讲授学时"], false, [2340, 2340, 2340, 2340]),
            makeRow(["practice_hours", "INTEGER", "—", "实践学时"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        Pbold("表 4  course_category（课程类别表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["category_id", "INTEGER", "PRIMARY KEY", "类别ID（自增）"], false, [2340, 2340, 2340, 2340]),
            makeRow(["category_name", "TEXT", "NOT NULL UNIQUE", "类别名称"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        Pbold("表 5  major_course（专业课程关联表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["id", "INTEGER", "PRIMARY KEY", "记录ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["major_id", "INTEGER", "FK → major", "专业ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["course_id", "INTEGER", "FK → course", "课程ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["category_id", "INTEGER", "FK → category", "课程类别ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["semester", "INTEGER", "—", "开课学期"], false, [2340, 2340, 2340, 2340]),
            makeRow(["is_required", "INTEGER", "DEFAULT 1", "是否必修（1=必修, 0=选修）"], false, [2340, 2340, 2340, 2340]),
            makeRow(["recommended_year", "INTEGER", "—", "建议修读年级"], false, [2340, 2340, 2340, 2340]),
            makeRow(["note", "TEXT", "—", "备注"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        Pbold("表 6  plan_source（数据来源表）"),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["字段名", "类型", "约束", "说明"], true, [2340, 2340, 2340, 2340]),
            makeRow(["source_id", "INTEGER", "PRIMARY KEY", "来源ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["major_id", "INTEGER", "FK → major", "专业ID"], false, [2340, 2340, 2340, 2340]),
            makeRow(["source_url", "TEXT", "—", "数据来源URL"], false, [2340, 2340, 2340, 2340]),
            makeRow(["source_file", "TEXT", "—", "源文件名"], false, [2340, 2340, 2340, 2340]),
            makeRow(["collect_date", "TEXT", "—", "采集日期"], false, [2340, 2340, 2340, 2340]),
            makeRow(["note", "TEXT", "—", "备注"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),

        H("4.3  主键、外键与约束设计", HeadingLevel.HEADING_2),
        P("各表的主键、外键及关键约束设计如下："),
        new Table({
          columnWidths: [2340, 2340, 2340, 2340],
          rows: [
            makeRow(["表名", "主键", "外键", "特殊约束"], true, [2340, 2340, 2340, 2340]),
            makeRow(["college", "college_id", "—", "college_name UNIQUE"], false, [2340, 2340, 2340, 2340]),
            makeRow(["major", "major_id", "college_id → college", "—"], false, [2340, 2340, 2340, 2340]),
            makeRow(["course", "course_id", "—", "course_code UNIQUE"], false, [2340, 2340, 2340, 2340]),
            makeRow(["course_category", "category_id", "—", "category_name UNIQUE"], false, [2340, 2340, 2340, 2340]),
            makeRow(["major_course", "id", "major_id, course_id, category_id", "UNIQUE(major_id, course_id)"], false, [2340, 2340, 2340, 2340]),
            makeRow(["plan_source", "source_id", "major_id → major", "—"], false, [2340, 2340, 2340, 2340]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        P("major_course 表设置了 UNIQUE(major_id, course_id) 联合唯一约束，确保同一专业不会重复录入同一课程。所有外键均启用了参照完整性约束（PRAGMA foreign_keys = ON）。"),

        // ═══ 5 系统设计 ═══
        H("5  系统设计", HeadingLevel.HEADING_1),
        H("5.1  整体架构", HeadingLevel.HEADING_2),
        P("系统采用三层架构："),
        new Paragraph({ numbering: { reference: "num2", level: 0 }, children: [new TextRun({ text: "数据访问层（database.py）：封装 SQLite 连接管理、数据库初始化等基础功能。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num2", level: 0 }, children: [new TextRun({ text: "业务逻辑层（queries.py、cleaner.py、importer.py）：实现数据清洗、导入和查询功能。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num2", level: 0 }, children: [new TextRun({ text: "表示层（cli.py）：提供命令行界面，接收用户输入并格式化输出查询结果。", size: 24, font: "SimSun" })] }),
        H("5.2  模块划分", HeadingLevel.HEADING_2),
        new Table({
          columnWidths: [2340, 2340, 4680],
          rows: [
            makeRow(["模块", "文件", "功能"], true, [2340, 2340, 4680]),
            makeRow(["配置", "config.py", "项目路径常量定义"], false, [2340, 2340, 4680]),
            makeRow(["数据库", "database.py", "连接管理、数据库初始化"], false, [2340, 2340, 4680]),
            makeRow(["爬虫", "crawler.py", "网页内容获取（辅助功能）"], false, [2340, 2340, 4680]),
            makeRow(["清洗", "cleaner.py", "数据清洗与标准化"], false, [2340, 2340, 4680]),
            makeRow(["导入", "importer.py", "CSV 数据导入 SQLite"], false, [2340, 2340, 4680]),
            makeRow(["查询", "queries.py", "6 个典型查询功能"], false, [2340, 2340, 4680]),
            makeRow(["CLI", "cli.py", "命令行界面"], false, [2340, 2340, 4680]),
          ]
        }),

        // ═══ 6 查询功能 ═══
        H("6  查询功能实现", HeadingLevel.HEADING_1),
        P("系统实现了 6 个查询功能（超过项目要求的最低 4 个），覆盖培养方案查询的主要场景。所有查询使用参数化 SQL，防止 SQL 注入。"),
        H("6.1  查询某专业的必修课列表", HeadingLevel.HEADING_2),
        P("通过专业名称查询其所有必修课程，返回课程代码、名称、学分、学时、开课学期、课程类别等信息。核心 SQL 如下："),
        Code("SELECT c.course_code, c.course_name, c.credits, c.total_hours,"),
        Code("       mc.semester, mc.recommended_year, cat.category_name"),
        Code("FROM major_course mc"),
        Code("JOIN major m ON mc.major_id = m.major_id"),
        Code("JOIN course c ON mc.course_id = c.course_id"),
        Code("WHERE m.major_name = ? AND mc.is_required = 1"),
        Code("ORDER BY mc.semester;"),
        H("6.2  查询课程的学分学时信息", HeadingLevel.HEADING_2),
        P("通过关键词模糊匹配课程名称，返回课程的学分、总学时、讲授学时和实践学时。"),
        H("6.3  查询专业的总学分要求", HeadingLevel.HEADING_2),
        P("返回指定专业的学位类型、学制、总学分要求，同时统计该专业已录入的课程数量和学分总和。"),
        H("6.4  查询开设某课程的所有专业", HeadingLevel.HEADING_2),
        P("通过课程名称关键词，查询所有开设该课程的专业及所属学院。此查询涉及 major_course、course、major、college 四表连接。"),
        H("6.5  课程关键词模糊搜索", HeadingLevel.HEADING_2),
        P("支持按关键词模糊搜索课程名称，返回匹配的课程列表。"),
        H("6.6  学院培养方案概览", HeadingLevel.HEADING_2),
        P("返回指定学院下所有专业的培养方案概览，包括专业名称、学位、学制、总学分、必修课/选修课数量等统计信息。"),

        // ═══ 7 实验与测试 ═══
        H("7  系统测试", HeadingLevel.HEADING_1),
        H("7.1  测试环境", HeadingLevel.HEADING_2),
        P("测试环境：Windows 11，Python 3.14.3，SQLite 3，pytest 9.1.0。项目使用 uv 进行依赖管理。"),
        H("7.2  测试内容与结果", HeadingLevel.HEADING_2),
        P("使用 pytest 编写了 16 个测试用例，覆盖数据清洗、数据库初始化、外键约束和所有查询功能。测试结果：16 个测试全部通过。"),
        new Table({
          columnWidths: [3120, 1560, 4680],
          rows: [
            makeRow(["测试模块", "测试数", "说明"], true, [3120, 1560, 4680]),
            makeRow(["test_cleaner.py", "5", "课程类别标准化、学分/学时提取、布尔值转换"], false, [3120, 1560, 4680]),
            makeRow(["test_database.py", "3", "数据库初始化、表结构验证、外键约束"], false, [3120, 1560, 4680]),
            makeRow(["test_queries.py", "8", "所有查询功能及列表功能"], false, [3120, 1560, 4680]),
          ]
        }),
        new Paragraph({ spacing: { after: 200 } }),
        H("7.3  典型测试用例", HeadingLevel.HEADING_2),
        P("以「查询必修课」为例，测试验证了以下断言："),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "查询「计算机科学与技术」专业的必修课列表返回结果非空", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "结果中包含「数据结构」课程", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "所有返回的课程类别属于必修类", size: 24, font: "SimSun" })] }),

        // ═══ 8 使用说明 ═══
        H("8  使用说明", HeadingLevel.HEADING_1),
        H("8.1  环境配置", HeadingLevel.HEADING_2),
        Code("pip install uv"),
        Code("cd swufe-plan-db"),
        Code("uv venv && uv pip install -e \".[dev]\""),
        H("8.2  数据流水线", HeadingLevel.HEADING_2),
        Code("uv run python -m swufe_plan_db.cli clean-data   # 数据清洗"),
        Code("uv run python -m swufe_plan_db.cli init-db      # 数据库初始化"),
        Code("uv run python -m swufe_plan_db.cli import-data   # 数据导入"),
        H("8.3  查询示例", HeadingLevel.HEADING_2),
        Code("uv run python -m swufe_plan_db.cli list-majors"),
        Code("uv run python -m swufe_plan_db.cli required-courses \"计算机科学与技术\""),
        Code("uv run python -m swufe_plan_db.cli course-info \"数据库\""),
        Code("uv run python -m swufe_plan_db.cli major-credits \"计算机科学与技术\""),
        Code("uv run python -m swufe_plan_db.cli course-majors \"高等数学\""),
        Code("uv run python -m swufe_plan_db.cli search-course \"数据\""),
        Code("uv run python -m swufe_plan_db.cli college-overview \"计算机科学与技术学院\""),
        H("8.4  运行测试", HeadingLevel.HEADING_2),
        Code("uv run pytest -v"),

        // ═══ 9 总结与反思 ═══
        H("9  总结与反思", HeadingLevel.HEADING_1),
        H("9.1  完成情况", HeadingLevel.HEADING_2),
        P("本项目成功实现了西南财经大学培养方案数据库系统的子模块 A，达到了预期目标。具体完成内容包括："),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "设计了 6 张关系表的完整数据库 Schema，包含主键、外键和约束", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "实现了数据清洗与导入流程，支持 Excel/CSV 输入", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "实现了 6 个查询功能（超过要求的最低 4 个）", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "提供了完整的 CLI 命令行界面", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "编写了 16 个 pytest 测试用例，全部通过", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "提供了完整的文档（README、报告大纲、ER 图、SQL 示例）", size: 24, font: "SimSun" })] }),
        H("9.2  不足与改进方向", HeadingLevel.HEADING_2),
        new Paragraph({ numbering: { reference: "num3", level: 0 }, children: [new TextRun({ text: "数据覆盖范围有限：仅覆盖 2 个学院、5 个专业，需补充更多学院的真实数据。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num3", level: 0 }, children: [new TextRun({ text: "爬虫功能基础：当前网页爬虫仅提供辅助功能，需要进一步适配教务处网页的实际结构。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num3", level: 0 }, children: [new TextRun({ text: "未实现跨校对比：不包含上海财经大学数据和跨校查询功能。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num3", level: 0 }, children: [new TextRun({ text: "未实现自然语言查询：不支持自然语言转 SQL 接口。", size: 24, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "num3", level: 0 }, children: [new TextRun({ text: "数据更新流程：当前需要手动重新运行清洗和导入流程来更新数据，未来可考虑增量更新。", size: 24, font: "SimSun" })] }),

        // ═══ References ═══
        H("参考文献", HeadingLevel.HEADING_1),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "西南财经大学教务处. 培养方案查询. https://jwc.swufe.edu.cn/", size: 22, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "SQLite Documentation. https://www.sqlite.org/docs.html", size: 22, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "Python Documentation — sqlite3. https://docs.python.org/3/library/sqlite3.html", size: 22, font: "SimSun" })] }),
        new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: [new TextRun({ text: "pandas Documentation. https://pandas.pydata.org/docs/", size: 22, font: "SimSun" })] }),
      ]
    }
  ]
});

Packer.toBuffer(doc).then(buf => {
  const outPath = "C:/FeverApps/Desktop/swufe-plan-db/docs/培养方案数据库系统报告.docx";
  fs.writeFileSync(outPath, buf);
  console.log("Report generated: " + outPath);
});
