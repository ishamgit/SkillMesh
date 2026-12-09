-- SkillMesh Seed Data: CSE Roles, Skills, Role Weights, Sample Students & Quizzes
PRAGMA foreign_keys = ON;

INSERT INTO roles (id, title, domain, description) VALUES
    (1, 'Backend Software Engineer', 'Systems & APIs', 'Designs scalable APIs, relational databases, caching layers, and reliable server architectures.'),
    (2, 'Data & Analytics Engineer', 'Data & BI', 'Builds clean SQL/ETL pipelines, analytical data models, and trustworthy business metrics.'),
    (3, 'AI / ML Engineer', 'Applied AI', 'Develops machine learning models, LLM/RAG workflows, and production inference services.'),
    (4, 'Full-Stack Web Developer', 'Product Engineering', 'Delivers end-to-end web experiences across modern frontends, REST APIs, and databases.'),
    (5, 'Cloud & DevOps Engineer', 'Infrastructure & SRE', 'Automates CI/CD, containerization, cloud infrastructure, and production observability.');

INSERT INTO skills (id, name, category, resource_title, resource_url) VALUES
    (1, 'SQL & Relational DBMS', 'Database', 'SQLBolt Interactive SQL Lessons', 'https://sqlbolt.com/'),
    (2, 'Python', 'Language', 'Official Python Tutorial', 'https://docs.python.org/3/tutorial/'),
    (3, 'JavaScript / TypeScript', 'Language', 'JavaScript.info Modern JS Guide', 'https://javascript.info/'),
    (4, 'REST API Design', 'Backend', 'RESTful API Design Best Practices', 'https://restfulapi.net/'),
    (5, 'Git & Version Control', 'Tooling', 'Pro Git Book (Official)', 'https://git-scm.com/book/en/v2'),
    (6, 'Data Structures & Algorithms', 'CS Core', 'NeetCode DSA Roadmap', 'https://neetcode.io/roadmap'),
    (7, 'Linux & Shell Scripting', 'Systems', 'Linux Journey Fundamentals', 'https://linuxjourney.com/'),
    (8, 'Docker & Containers', 'DevOps', 'Docker Official Get Started Guide', 'https://docs.docker.com/get-started/'),
    (9, 'React / Frontend UI', 'Frontend', 'React Official Learn Docs', 'https://react.dev/learn'),
    (10, 'PostgreSQL Optimization', 'Database', 'Use The Index, Luke', 'https://use-the-index-luke.com/'),
    (11, 'Data Modeling & ETL', 'Data', 'dbt Analytics Engineering Guide', 'https://docs.getdbt.com/guides'),
    (12, 'Pandas & Data Analysis', 'Data', 'Kaggle Pandas Micro-Course', 'https://www.kaggle.com/learn/pandas'),
    (13, 'Statistics & Probability', 'CS Core', 'Seeing Theory Visual Statistics', 'https://seeing-theory.brown.edu/'),
    (14, 'Machine Learning (Scikit-Learn)', 'AI/ML', 'Scikit-Learn User Guide', 'https://scikit-learn.org/stable/user_guide.html'),
    (15, 'Deep Learning (PyTorch)', 'AI/ML', 'PyTorch 60-Minute Blitz', 'https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html'),
    (16, 'LLM & RAG Engineering', 'AI/ML', 'Prompt & RAG Engineering Guide', 'https://www.promptingguide.ai/'),
    (17, 'CI/CD & GitHub Actions', 'DevOps', 'GitHub Actions Quickstart', 'https://docs.github.com/en/actions/quickstart'),
    (18, 'Cloud Fundamentals', 'DevOps', 'AWS Cloud Practitioner Essentials', 'https://aws.amazon.com/training/'),
    (19, 'System Design & Caching', 'Backend', 'System Design Primer', 'https://github.com/donnemartin/system-design-primer'),
    (20, 'Automated Testing & QA', 'Engineering', 'Pytest Getting Started', 'https://docs.pytest.org/en/stable/getting-started.html');

-- Role 1: Backend Software Engineer
INSERT INTO role_skills (role_id, skill_id, required_level, weight) VALUES
    (1, 1, 4, 20),  -- SQL & Relational DBMS
    (1, 2, 4, 15),  -- Python
    (1, 4, 4, 18),  -- REST API Design
    (1, 5, 3, 10),  -- Git
    (1, 6, 4, 12),  -- DSA
    (1, 8, 3, 10),  -- Docker
    (1, 19, 3, 8),  -- System Design
    (1, 20, 3, 7);  -- Testing

-- Role 2: Data & Analytics Engineer
INSERT INTO role_skills (role_id, skill_id, required_level, weight) VALUES
    (2, 1, 5, 25),  -- SQL & Relational DBMS
    (2, 10, 4, 15), -- PostgreSQL Optimization
    (2, 11, 4, 20), -- Data Modeling & ETL
    (2, 2, 4, 15),  -- Python
    (2, 12, 4, 15), -- Pandas
    (2, 13, 3, 10); -- Statistics

-- Role 3: AI / ML Engineer
INSERT INTO role_skills (role_id, skill_id, required_level, weight) VALUES
    (3, 2, 5, 20),  -- Python
    (3, 13, 4, 15), -- Statistics
    (3, 14, 4, 20), -- Machine Learning
    (3, 15, 4, 15), -- Deep Learning
    (3, 16, 4, 15), -- LLM & RAG
    (3, 1, 3, 8),   -- SQL
    (3, 8, 3, 7);   -- Docker

-- Role 4: Full-Stack Web Developer
INSERT INTO role_skills (role_id, skill_id, required_level, weight) VALUES
    (4, 3, 4, 20),  -- JavaScript / TypeScript
    (4, 9, 4, 20),  -- React
    (4, 4, 4, 15),  -- REST API Design
    (4, 1, 4, 15),  -- SQL & Relational DBMS
    (4, 5, 3, 10),  -- Git
    (4, 20, 3, 10), -- Automated Testing
    (4, 8, 3, 10);  -- Docker

-- Role 5: Cloud & DevOps Engineer
INSERT INTO role_skills (role_id, skill_id, required_level, weight) VALUES
    (5, 7, 4, 20),  -- Linux
    (5, 8, 5, 22),  -- Docker
    (5, 17, 4, 18), -- CI/CD
    (5, 18, 4, 18), -- Cloud
    (5, 5, 4, 12),  -- Git
    (5, 2, 3, 10);  -- Python

-- Sample CSE Students
INSERT INTO users (id, name, email, github_username, target_role_id) VALUES
    (1, 'Aarav Sharma', 'aarav.cse@college.edu', 'torvalds', 1),
    (2, 'Priya Nair', 'priya.cse@college.edu', 'wesm', 2),
    (3, 'Rohan Verma', 'rohan.cse@college.edu', 'karpathy', 3);

-- Initial student skills
INSERT INTO user_skills (user_id, skill_id, proficiency_level, verified, source) VALUES
    (1, 1, 3, 0, 'manual'),
    (1, 2, 4, 1, 'github'),
    (1, 5, 3, 1, 'github'),
    (1, 6, 3, 0, 'manual'),
    (2, 1, 4, 1, 'assessment'),
    (2, 2, 4, 1, 'github'),
    (2, 12, 3, 0, 'manual'),
    (3, 2, 4, 1, 'github'),
    (3, 14, 3, 0, 'manual');

-- Sample GitHub evidence
INSERT INTO github_evidence (user_id, skill_id, repo_name, repo_url, detected_language, stars) VALUES
    (1, 2, 'campus-api-starter', 'https://github.com/example/campus-api-starter', 'Python', 14),
    (1, 5, 'dsa-practice-hub', 'https://github.com/example/dsa-practice-hub', 'Markdown', 9),
    (2, 12, 'placement-data-explorer', 'https://github.com/example/placement-data-explorer', 'Jupyter Notebook', 21);

-- =====================================================================
-- SKILL VERIFICATION QUIZ BANK
-- =====================================================================

-- Skill 1: SQL & Relational DBMS
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (1, 'Which normal form eliminates transitive dependencies of non-key attributes on a candidate key?', '1NF', '2NF', '3NF', 'Unnormalized Form', 'C', 'medium'),
    (1, 'Which SQL clause is used to filter aggregated groups created by GROUP BY?', 'WHERE', 'HAVING', 'ORDER BY', 'DISTINCT', 'B', 'easy'),
    (1, 'What does an INNER JOIN return when joining Table A and Table B?', 'All rows from Table A and matching rows from B', 'Only rows with matching join keys in both tables', 'All rows from both tables with NULLs', 'Cartesian product regardless of condition', 'B', 'easy'),
    (1, 'Why do we create an index on a frequently queried foreign key column?', 'To enforce 1NF automatically', 'To reduce table disk size', 'To speed up JOIN and WHERE lookups', 'To disable NULL values', 'C', 'medium');

-- Skill 2: Python
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (2, 'Which Python built-in data structure guarantees unique elements and O(1) average membership lookup?', 'list', 'tuple', 'set', 'deque', 'C', 'easy'),
    (2, 'What is the purpose of a context manager (with statement) when opening a file or DB connection?', 'It compiles the file to C', 'It guarantees cleanup/closing even if an exception occurs', 'It runs the block in a new thread', 'It disables garbage collection', 'B', 'medium'),
    (2, 'What does list comprehension [x*x for x in range(4) if x % 2 == 0] produce?', '[0, 4]', '[0, 1, 4, 9]', '[2, 4]', '[0, 2]', 'A', 'easy');

-- Skill 3: JavaScript / TypeScript
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (3, 'What does === check in JavaScript compared to ==?', 'Value equality only', 'Reference equality for primitives only', 'Strict equality without implicit type coercion', 'Asynchronous equality', 'C', 'easy'),
    (3, 'Which keyword pauses execution inside an async function until a Promise settles?', 'defer', 'yield', 'await', 'sync', 'C', 'easy'),
    (3, 'What is the primary benefit of TypeScript interfaces over plain JavaScript objects?', 'Faster browser rendering', 'Compile-time static type checking and clearer contracts', 'Automatic SQL generation', 'Built-in CSS styling', 'B', 'medium');

-- Skill 4: REST API Design
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (4, 'Which HTTP status code is most appropriate when a POST request successfully creates a new resource?', '200 OK', '201 Created', '204 No Content', '400 Bad Request', 'B', 'easy'),
    (4, 'Which HTTP methods are idempotent by specification?', 'POST and PATCH', 'GET, PUT, and DELETE', 'POST and CONNECT', 'Only GET', 'B', 'medium'),
    (4, 'How should a REST API indicate that client input failed validation rules?', '500 Internal Server Error', '302 Found', '400 Bad Request or 422 Unprocessable Entity', '200 OK with empty body', 'C', 'medium');

-- Skill 5: Git & Version Control
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (5, 'Which command creates and switches to a new branch named feature/api in modern Git?', 'git branch --delete feature/api', 'git checkout -b feature/api', 'git merge feature/api', 'git init feature/api', 'B', 'easy'),
    (5, 'What is the difference between git fetch and git pull?', 'git fetch downloads remote changes without merging; git pull fetches and merges/rebases', 'git pull only works offline', 'git fetch deletes local branches', 'There is no difference', 'A', 'medium'),
    (5, 'Which file prevents temporary artifacts or secrets like .env from being tracked by Git?', '.gitkeep', '.gitignore', '.gitattributes', 'README.md', 'B', 'easy');

-- Skill 6: Data Structures & Algorithms
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (6, 'What is the time complexity of binary search on a sorted array of n elements?', 'O(n)', 'O(log n)', 'O(n log n)', 'O(1)', 'B', 'easy'),
    (6, 'Which data structure is used by Breadth-First Search (BFS) on a graph?', 'Stack', 'Queue', 'Min-Heap', 'Trie', 'B', 'easy'),
    (6, 'Which sorting algorithm has O(n log n) worst-case time complexity and is stable?', 'Quick Sort', 'Bubble Sort', 'Merge Sort', 'Selection Sort', 'C', 'medium');

-- Skill 7: Linux & Shell Scripting
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (7, 'What does chmod 755 script.sh grant?', 'Read/write/execute to everyone', 'Read/write/execute to owner; read/execute to group and others', 'Read-only to owner', 'Execute-only to root', 'B', 'medium'),
    (7, 'Which command searches recursively for a text pattern inside files?', 'grep -rn', 'ls -la', 'mkdir -p', 'pwd', 'A', 'easy'),
    (7, 'What does the pipe operator | do in a Unix shell?', 'Runs two commands in parallel without connection', 'Passes stdout of the left command to stdin of the right command', 'Writes output to /dev/null', 'Restarts the terminal', 'B', 'easy');

-- Skill 8: Docker & Containers
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (8, 'What is the difference between a Docker image and a Docker container?', 'An image is a read-only template; a container is a running instance of an image', 'A container cannot run Linux processes', 'An image requires a VM hypervisor per process', 'They are identical terms', 'A', 'easy'),
    (8, 'Which Dockerfile instruction defines the default command executed when a container starts?', 'COPY', 'EXPOSE', 'CMD', 'ARG', 'C', 'easy'),
    (8, 'Why do we use Docker volumes for database containers?', 'To make images larger', 'To persist data independently of container restarts or removal', 'To expose port 80', 'To compile Python bytecode', 'B', 'medium');

-- Skill 9: React / Frontend UI
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (9, 'Why should list items rendered with .map() in React have a stable unique key prop?', 'To encrypt DOM nodes', 'So React can track which items changed, were added, or removed efficiently', 'To bypass CSS rules', 'To enable SQL queries', 'B', 'easy'),
    (9, 'Which React hook is used to synchronize a component with an external API or side effect?', 'useMemo', 'useEffect', 'useRef', 'useId', 'B', 'easy'),
    (9, 'What happens when you call a useState setter function with a new value?', 'The page reloads completely', 'React schedules a re-render of the component with the updated state', 'It mutates props directly', 'It clears localStorage', 'B', 'easy');

-- Skill 10: PostgreSQL Optimization
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (10, 'Which SQL command shows the execution plan and whether an index scan or sequential scan is used?', 'DESCRIBE TABLE', 'EXPLAIN ANALYZE', 'SHOW TRIGGERS', 'VACUUM', 'B', 'medium'),
    (10, 'When can a composite index on (user_id, created_at) be skipped by the planner?', 'When filtering on user_id alone', 'When filtering only on created_at without user_id (leftmost prefix rule)', 'When sorting by created_at for a specific user_id', 'Never', 'B', 'hard'),
    (10, 'What is the N+1 query problem in backend applications?', 'Adding 1 extra column to a table', 'Executing 1 query for parent rows plus N separate queries for child rows instead of a JOIN', 'Using more than 1 database index', 'Running SQLite in read-only mode', 'B', 'medium');

-- Skill 11: Data Modeling & ETL
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (11, 'In a star schema, what do fact tables primarily store?', 'Descriptive lookup attributes like category names', 'Quantitative measurements/events and foreign keys to dimension tables', 'UI CSS themes', 'Encrypted user passwords only', 'B', 'medium'),
    (11, 'What does the T stand for in ETL pipelines?', 'Transfer', 'Transform', 'Trigger', 'Truncate', 'B', 'easy'),
    (11, 'Why should ETL ingestion jobs be idempotent?', 'So re-running a failed job produces the same clean target state without duplicates', 'So they run slower', 'So they skip schema checks', 'To disable foreign keys', 'A', 'medium');

-- Skill 12: Pandas & Data Analysis
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (12, 'Which Pandas method fills missing NaN values with a specified value or strategy?', 'dropna()', 'fillna()', 'groupby()', 'melt()', 'B', 'easy'),
    (12, 'What is the difference between .loc and .iloc in Pandas?', '.loc selects by label; .iloc selects by integer position', '.iloc selects by column name', '.loc only works on NumPy arrays', 'They are identical', 'A', 'medium'),
    (12, 'Which method computes summary statistics (count, mean, std, quartiles) for numeric columns?', 'df.info()', 'df.head()', 'df.describe()', 'df.dtypes', 'C', 'easy');

-- Skill 14: Machine Learning (Scikit-Learn)
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (14, 'Why must feature scaling (e.g., StandardScaler) be fit only on the training set before transforming the test set?', 'To speed up plotting', 'To prevent data leakage from the test distribution into training', 'Because test sets cannot have floats', 'To increase model variance', 'B', 'medium'),
    (14, 'Which metric is best suited for an imbalanced binary classification problem like fraud detection?', 'Raw accuracy alone', 'Precision, Recall, and F1-Score / PR-AUC', 'R-squared', 'Mean Absolute Error', 'B', 'medium'),
    (14, 'What does high training accuracy paired with low validation accuracy indicate?', 'Underfitting', 'Overfitting', 'Optimal generalization', 'Missing labels', 'B', 'easy');

-- Skill 17: CI/CD & GitHub Actions
INSERT INTO assessment_questions (skill_id, question_text, option_a, option_b, option_c, option_d, correct_option, difficulty) VALUES
    (17, 'What is the primary goal of Continuous Integration (CI)?', 'Deploying directly without tests', 'Automatically building and testing code changes on every push or pull request', 'Replacing version control', 'Writing documentation manually', 'B', 'easy'),
    (17, 'Where are GitHub Actions workflow YAML files stored in a repository?', '.github/workflows/', 'ci/scripts/', 'node_modules/', 'docs/actions/', 'A', 'easy'),
    (17, 'How should API keys or deployment tokens be stored for CI pipelines?', 'Hardcoded in app.py', 'Committed in config.json', 'Stored in encrypted Repository Secrets', 'Printed in console logs', 'C', 'easy');
