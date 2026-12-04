from database import get_db_connection

from services.submission_service import evaluate_submission


# Find a problem from the database
connection = get_db_connection()

try:
    problem = connection.execute(
        "SELECT problem_id, title FROM problems LIMIT 1"
    ).fetchone()
finally:
    connection.close()


if problem is None:
    print("No programming problem found.")

else:
    problem_id = problem["problem_id"]

    print("Testing problem:", problem["title"])

    # Example solution for an addition problem.
    # Change this code if your selected problem is different.
    source_code = """
a, b = map(int, input().split())
print(a + b)
"""

    try:
        result = evaluate_submission(
            problem_id,
            "python",
            source_code
        )

        print("\nEvaluation completed.")
        print("Total test cases:", result["total"])
        print("Executed:", result["executed"])
        print("Passed:", result["passed"])
        print("Failed:", result["failed"])

        print("\nIndividual results:")

        for item in result["results"]:
            print(
                "Test case:",
                item["test_id"],
                "| Status:",
                item["status"]
            )

    except Exception as error:
        print("Evaluation failed:", error)