-- ============================================================
-- 西南财经大学培养方案数据库 Schema
-- ============================================================

-- 1. college 学院表
CREATE TABLE IF NOT EXISTS college (
    college_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    college_name TEXT NOT NULL UNIQUE
);

-- 2. major 专业表
CREATE TABLE IF NOT EXISTS major (
    major_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    college_id    INTEGER NOT NULL,
    major_name    TEXT NOT NULL,
    degree        TEXT,
    duration_years INTEGER DEFAULT 4,
    total_credits REAL,
    FOREIGN KEY (college_id) REFERENCES college(college_id)
);

-- 3. course 课程表
CREATE TABLE IF NOT EXISTS course (
    course_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code   TEXT UNIQUE,
    course_name   TEXT NOT NULL,
    credits       REAL,
    total_hours   INTEGER,
    lecture_hours INTEGER,
    practice_hours INTEGER
);

-- 4. course_category 课程类别表
CREATE TABLE IF NOT EXISTS course_category (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);

-- 5. major_course 专业课程关联表（多对多）
CREATE TABLE IF NOT EXISTS major_course (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    major_id        INTEGER NOT NULL,
    course_id       INTEGER NOT NULL,
    category_id     INTEGER,
    semester        INTEGER,
    is_required     INTEGER DEFAULT 1,
    recommended_year INTEGER,
    note            TEXT,
    FOREIGN KEY (major_id)    REFERENCES major(major_id),
    FOREIGN KEY (course_id)   REFERENCES course(course_id),
    FOREIGN KEY (category_id) REFERENCES course_category(category_id),
    UNIQUE(major_id, course_id)
);

-- 6. plan_source 数据来源表
CREATE TABLE IF NOT EXISTS plan_source (
    source_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    major_id     INTEGER NOT NULL,
    source_url   TEXT,
    source_file  TEXT,
    collect_date TEXT,
    note         TEXT,
    FOREIGN KEY (major_id) REFERENCES major(major_id)
);
