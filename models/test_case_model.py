
from database import get_db_connection


def add_test_case(problem_id, input_data, expected_output, is_sample):
    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO test_cases
            (problem_id, input, expected_output, is_sample)
            VALUES (?, ?, ?, ?)
            """,
            (problem_id, input_data, expected_output, is_sample)
        )

        connection.commit()
        return True

    except Exception as error:
        print("Error adding test case:", error)
        return False

    finally:
        connection.close()


def get_test_cases(problem_id):
    connection = get_db_connection()

    try:
        cases = connection.execute(
            """
            SELECT * FROM test_cases
            WHERE problem_id = ?
            ORDER BY test_id
            """,
            (problem_id,)
        ).fetchall()

        return cases

    finally:
        connection.close()


def delete_test_case(test_id):
    connection = get_db_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM test_cases WHERE test_id = ?",
            (test_id,)
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Error deleting test case:", error)
        return False

    finally:
        connection.close()
def get_hidden_test_cases(problem_id):
    connection = get_db_connection()

    try:
        test_cases = connection.execute(
            """
            SELECT test_id, input, expected_output
            FROM test_cases
            WHERE problem_id = ? AND is_sample = 0
            ORDER BY test_id
            """,
            (problem_id,)
        ).fetchall()

        return test_cases

    finally:
        connection.close()