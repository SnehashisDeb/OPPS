
from database import get_db_connection


def save_submission(user_id, problem_id, language, source_code, verdict, test_results):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO submissions
            (user_id, problem_id, language, source_code, verdict)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, problem_id, language, source_code, verdict)
        )

        submission_id = cursor.lastrowid

        for result in test_results:
            cursor.execute(
                """
                INSERT INTO submission_results
                (submission_id, test_id, status, actual_output)
                VALUES (?, ?, ?, ?)
                """,
                (
                    submission_id,
                    result["test_id"],
                    result["status"],
                    result.get("actual_output", "")
                )
            )

        connection.commit()
        return submission_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_user_submissions(user_id):
    connection = get_db_connection()

    try:
        submissions = connection.execute(
            """
            SELECT
                s.submission_id,
                s.problem_id,
                p.title AS problem_title,
                s.language,
                s.verdict,
                s.created_at
            FROM submissions s
            JOIN problems p
                ON s.problem_id = p.problem_id
            WHERE s.user_id = ?
            ORDER BY s.created_at DESC
            """,
            (user_id,)
        ).fetchall()

        return submissions

    finally:
        connection.close()


def get_submission_details(submission_id, user_id):
    connection = get_db_connection()

    try:
        submission = connection.execute(
            """
            SELECT
                s.submission_id,
                s.user_id,
                s.problem_id,
                p.title AS problem_title,
                s.language,
                s.source_code,
                s.verdict,
                s.created_at
            FROM submissions s
            JOIN problems p
                ON s.problem_id = p.problem_id
            WHERE s.submission_id = ?
              AND s.user_id = ?
            """,
            (submission_id, user_id)
        ).fetchone()

        if submission is None:
            return None

        results = connection.execute(
            """
            SELECT
                sr.result_id,
                sr.test_id,
                sr.status
            FROM submission_results sr
            JOIN test_cases tc
                ON sr.test_id = tc.test_id
            WHERE sr.submission_id = ?
              AND tc.is_sample = 0
            ORDER BY sr.result_id
            """,
            (submission_id,)
        ).fetchall()

        return {
            "submission": submission,
            "results": results
        }

    finally:
        connection.close()
