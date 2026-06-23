# ER 图说明

## Mermaid ER 图

```mermaid
erDiagram
    COLLEGE ||--o{ MAJOR : "包含"
    MAJOR ||--o{ MAJOR_COURSE : "开设"
    COURSE ||--o{ MAJOR_COURSE : "属于"
    COURSE_CATEGORY ||--o{ MAJOR_COURSE : "分类"
    MAJOR ||--o{ PLAN_SOURCE : "来源"

    COLLEGE {
        INTEGER college_id PK
        TEXT    college_name UK
    }

    MAJOR {
        INTEGER major_id PK
        INTEGER college_id FK
        TEXT    major_name
        TEXT    degree
        INTEGER duration_years
        REAL    total_credits
    }

    COURSE {
        INTEGER course_id PK
        TEXT    course_code UK
        TEXT    course_name
        REAL    credits
        INTEGER total_hours
        INTEGER lecture_hours
        INTEGER practice_hours
    }

    COURSE_CATEGORY {
        INTEGER category_id PK
        TEXT    category_name UK
    }

    MAJOR_COURSE {
        INTEGER id PK
        INTEGER major_id FK
        INTEGER course_id FK
        INTEGER category_id FK
        INTEGER semester
        INTEGER is_required
        INTEGER recommended_year
        TEXT    note
    }

    PLAN_SOURCE {
        INTEGER source_id PK
        INTEGER major_id FK
        TEXT    source_url
        TEXT    source_file
        TEXT    collect_date
        TEXT    note
    }
```

## 实体关系说明

| 关系 | 类型 | 说明 |
|------|------|------|
| COLLEGE → MAJOR | 一对多 | 一个学院包含多个专业 |
| MAJOR ↔ COURSE | 多对多 | 通过 MAJOR_COURSE 关联表实现 |
| COURSE_CATEGORY → MAJOR_COURSE | 一对多 | 一个类别对应多门专业课程记录 |
| MAJOR → PLAN_SOURCE | 一对多 | 一个专业可有多个数据来源 |

## 设计要点

1. **college ↔ major** 是一对多关系，major.college_id 为外键
2. **major ↔ course** 是多对多关系，通过 major_course 关联表实现
3. major_course 包含关联属性：开课学期、是否必修、建议修读年级等
4. course_category 作为独立的分类表，支持课程类别标准化
5. major_course 设置 UNIQUE(major_id, course_id) 约束，避免同一专业重复录入同一课程
6. plan_source 记录每个专业的数据来源，便于追溯
