
from database import get_db_connection


def add_problem(title, description, difficulty, constraints):
    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO problems (title, description, difficulty, constraints)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, difficulty, constraints)
        )
        connection.commit()
        return True

    except Exception as error:
        print("Error adding problem:", error)
        return False

    finally:
        connection.close()


def get_all_problems():
    connection = get_db_connection()

    try:
        problems = connection.execute(
            "SELECT * FROM problems ORDER BY problem_id DESC"
        ).fetchall()

        return problems

    finally:
        connection.close()


def get_problem_by_id(problem_id):
    connection = get_db_connection()

    try:
        problem = connection.execute(
            "SELECT * FROM problems WHERE problem_id = ?",
            (problem_id,)
        ).fetchone()

        return problem

    finally:
        connection.close()


def update_problem(problem_id, title, description, difficulty, constraints):
    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE problems
            SET title = ?, description = ?, difficulty = ?, constraints = ?
            WHERE problem_id = ?
            """,
            (title, description, difficulty, constraints, problem_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error updating problem:", error)
        return False

    finally:
        connection.close()


def delete_problem(problem_id):
    connection = get_db_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM problems WHERE problem_id = ?",
            (problem_id,)
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error deleting problem:", error)
        return False

    finally:
        connection.close()

def get_sample_test_cases(problem_id):
    connection = get_db_connection()

    try:
        test_cases = connection.execute(
            """
            SELECT test_id, input, expected_output
            FROM test_cases
            WHERE problem_id = ? AND is_sample = 1
            ORDER BY test_id
            """,
            (problem_id,)
        ).fetchall()

        return test_cases

    finally:
        connection.close()
