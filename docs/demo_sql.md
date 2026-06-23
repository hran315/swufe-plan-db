# SQL 查询示例

以下 SQL 可直接在 SQLite 中执行，也可通过 CLI 命令运行。

---

## 1. 查询某专业的必修课列表

**SQL:**
```sql
SELECT c.course_code, c.course_name, c.credits, c.total_hours,
       mc.semester, mc.recommended_year, cat.category_name
FROM major_course mc
JOIN major m   ON mc.major_id = m.major_id
JOIN course c   ON mc.course_id = c.course_id
LEFT JOIN course_category cat ON mc.category_id = cat.category_id
WHERE m.major_name = '计算机科学与技术' AND mc.is_required = 1
ORDER BY mc.semester;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli required-courses "计算机科学与技术"
```

---

## 2. 查询某门课程的学分学时信息

**SQL:**
```sql
SELECT course_code, course_name, credits, total_hours, lecture_hours, practice_hours
FROM course
WHERE course_name LIKE '%数据库%'
ORDER BY course_code;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli course-info "数据库"
```

---

## 3. 查询某专业的总学分要求

**SQL:**
```sql
SELECT m.major_name, m.degree, m.duration_years, m.total_credits,
       COUNT(mc.course_id) AS course_count,
       SUM(c.credits) AS sum_course_credits
FROM major m
LEFT JOIN major_course mc ON m.major_id = mc.major_id
LEFT JOIN course c ON mc.course_id = c.course_id
WHERE m.major_name = '计算机科学与技术'
GROUP BY m.major_id;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli major-credits "计算机科学与技术"
```

---

## 4. 查询开设某门课程的所有专业

**SQL:**
```sql
SELECT DISTINCT m.major_name, co.college_name,
       c.course_code, c.course_name, mc.semester, mc.is_required
FROM major_course mc
JOIN course c  ON mc.course_id = c.course_id
JOIN major m   ON mc.major_id = m.major_id
JOIN college co ON m.college_id = co.college_id
WHERE c.course_name LIKE '%高等数学%'
ORDER BY co.college_name, m.major_name;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli course-majors "高等数学"
```

---

## 5. 模糊搜索课程名称

**SQL:**
```sql
SELECT course_code, course_name, credits, total_hours
FROM course
WHERE course_name LIKE '%数据%'
ORDER BY course_code;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli search-course "数据"
```

---

## 6. 查询某学院培养方案概览

**SQL:**
```sql
SELECT co.college_name, m.major_name, m.degree, m.duration_years,
       m.total_credits,
       COUNT(mc.course_id) AS course_count,
       SUM(CASE WHEN mc.is_required = 1 THEN 1 ELSE 0 END) AS required_count,
       SUM(CASE WHEN mc.is_required = 0 THEN 1 ELSE 0 END) AS elective_count
FROM college co
JOIN major m          ON co.college_id = m.college_id
LEFT JOIN major_course mc ON m.major_id = mc.major_id
WHERE co.college_name = '计算机科学与技术学院'
GROUP BY m.major_id
ORDER BY m.major_name;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli college-overview "计算机科学与技术学院"
```

---

## 7. 列出所有专业及其所属学院

**SQL:**
```sql
SELECT m.major_name, co.college_name, m.degree, m.total_credits
FROM major m
JOIN college co ON m.college_id = co.college_id
ORDER BY co.college_name, m.major_name;
```

**CLI:**
```bash
uv run python -m swufe_plan_db.cli list-majors
```

---

## 8. 查询各学院开设的课程总数

**SQL:**
```sql
SELECT co.college_name,
       COUNT(DISTINCT m.major_id) AS major_count,
       COUNT(DISTINCT mc.course_id) AS course_count,
       SUM(c.credits) AS total_credits_sum
FROM college co
JOIN major m           ON co.college_id = m.college_id
JOIN major_course mc   ON m.major_id = mc.major_id
JOIN course c          ON mc.course_id = c.course_id
GROUP BY co.college_id
ORDER BY co.college_name;
```

---

## 9. 查询某专业的选修课列表

**SQL:**
```sql
SELECT c.course_code, c.course_name, c.credits, mc.semester, cat.category_name
FROM major_course mc
JOIN major m   ON mc.major_id = m.major_id
JOIN course c   ON mc.course_id = c.course_id
LEFT JOIN course_category cat ON mc.category_id = cat.category_id
WHERE m.major_name = '计算机科学与技术' AND mc.is_required = 0
ORDER BY mc.semester;
```

---

## 10. 查询学分大于等于 4 的所有课程

**SQL:**
```sql
SELECT course_code, course_name, credits, total_hours
FROM course
WHERE credits >= 4.0
ORDER BY credits DESC, course_code;
```
