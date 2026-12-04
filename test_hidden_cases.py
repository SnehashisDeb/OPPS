from models.test_case_model import get_hidden_test_cases
from database import get_db_connection

connection = get_db_connection()

try:
    problem = connection.execute(
        "SELECT problem_id FROM problems LIMIT 1"
    ).fetchone()
finally:
    connection.close()

if problem is None:
    print("No programming problems found.")
else:
    problem_id = problem["problem_id"]

    hidden_cases = get_hidden_test_cases(problem_id)

    print("Problem ID:", problem_id)
    print("Hidden test cases found:", len(hidden_cases))

    for case in hidden_cases:
        print("Test case ID:", case["test_id"])