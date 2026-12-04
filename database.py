
import sqlite3
from pathlib import Path
from config import Config


def get_db_connection():
    Path(Config.DATABASE).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(Config.DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    connection = get_db_connection()

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student'
                CHECK(role IN ('student', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS problems (
            problem_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            difficulty TEXT NOT NULL
                CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
            constraints TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS test_cases (
            test_id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_id INTEGER NOT NULL,
            input TEXT NOT NULL,
            expected_output TEXT NOT NULL,
            is_sample INTEGER NOT NULL DEFAULT 0
                CHECK(is_sample IN (0, 1)),
            FOREIGN KEY (problem_id)
                REFERENCES problems(problem_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS submissions (
            submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            problem_id INTEGER NOT NULL,
            language TEXT NOT NULL
                CHECK(language IN ('C', 'C++', 'Python')),
            source_code TEXT NOT NULL,
            verdict TEXT NOT NULL DEFAULT 'Processing',
            execution_time REAL,
            memory_used REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)
                REFERENCES users(user_id),
            FOREIGN KEY (problem_id)
                REFERENCES problems(problem_id)
        );

        CREATE TABLE IF NOT EXISTS submission_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            submission_id INTEGER NOT NULL,
            test_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            actual_output TEXT,
            FOREIGN KEY (submission_id)
                REFERENCES submissions(submission_id) ON DELETE CASCADE,
            FOREIGN KEY (test_id)
                REFERENCES test_cases(test_id)
        );
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    init_db()
    print("OPPS database initialized successfully!")
