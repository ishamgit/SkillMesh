# SkillMesh — Entity-Relationship Diagram & Normalization Notes

## 1. ER Diagram

```mermaid
erDiagram
    USERS ||--o{ USER_SKILLS : "possesses"
    SKILLS ||--o{ USER_SKILLS : "tracked_in"
    USERS ||--o{ GITHUB_EVIDENCE : "links"
    SKILLS ||--o{ GITHUB_EVIDENCE : "evidenced_by"
    ROLES ||--o{ ROLE_SKILLS : "requires"
    SKILLS ||--o{ ROLE_SKILLS : "required_by"
    SKILLS ||--o{ ASSESSMENT_QUESTIONS : "tested_by"
    USERS ||--o{ ASSESSMENT_ATTEMPTS : "takes"
    SKILLS ||--o{ ASSESSMENT_ATTEMPTS : "evaluated_on"
    USERS ||--o{ ROADMAP_ITEMS : "follows"
    ROLES ||--o{ ROADMAP_ITEMS : "targets"
    SKILLS ||--o{ ROADMAP_ITEMS : "addresses"
    USERS ||--o{ AUDIT_LOG : "recorded_for"

    USERS {
        int id PK
        text name
        text email UK
        text github_username
        int target_role_id FK
        text created_at
    }

    ROLES {
        int id PK
        text title UK
        text domain
        text description
    }

    SKILLS {
        int id PK
        text name UK
        text category
        text resource_title
        text resource_url
    }

    ROLE_SKILLS {
        int role_id PK,FK
        int skill_id PK,FK
        int required_level
        int weight
    }

    USER_SKILLS {
        int user_id PK,FK
        int skill_id PK,FK
        int proficiency_level
        int verified
        text source
        text updated_at
    }

    GITHUB_EVIDENCE {
        int id PK
        int user_id FK
        int skill_id FK
        text repo_name
        text repo_url
        text detected_language
        int stars
        text synced_at
    }

    ASSESSMENT_QUESTIONS {
        int id PK
        int skill_id FK
        text question_text
        text option_a
        text option_b
        text option_c
        text option_d
        text correct_option
        text difficulty
    }

    ASSESSMENT_ATTEMPTS {
        int id PK
        int user_id FK
        int skill_id FK
        int score_percent
        int total_questions
        int correct_answers
        int passed
        text attempted_at
    }

    ROADMAP_ITEMS {
        int id PK
        int user_id FK
        int role_id FK
        int skill_id FK
        int week_number
        int priority_score
        text action_title
        text status
        text created_at
    }

    AUDIT_LOG {
        int id PK
        int user_id FK
        text entity_type
        text action
        text details
        text created_at
    }
```

## 2. Normalization Summary (1NF → 3NF)

- **1NF (First Normal Form):** All attributes are atomic (no comma-separated lists of skills inside `users` or `roles`); every table has a primary key.
- **2NF (Second Normal Form):** Junction tables `role_skills(role_id, skill_id)` and `user_skills(user_id, skill_id)` store attributes (`required_level`, `weight`, `proficiency_level`, `verified`) that depend on the **full composite key**, not just one part of it.
- **3NF (Third Normal Form):** Role metadata (`title`, `domain`) lives only in `roles`, and skill metadata (`name`, `category`, `resource_url`) lives only in `skills`, removing transitive dependencies from `role_skills`, `user_skills`, and `roadmap_items`.
