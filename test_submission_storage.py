from database import get_db_connection

connection = get_db_connection()

try:
    submissions = connection.execute(
        """
        SELECT
            submission_id,
            user_id,
            problem_id,
            language,
            verdict,
            created_at
        FROM submissions
        ORDER BY submission_id DESC
        LIMIT 5
        """
    ).fetchall()

    print("Recent submissions:")

    for submission in submissions:
        print(dict(submission))

    print("\nSubmission test results:")

    results = connection.execute(
        """
        SELECT
            result_id,
            submission_id,
            test_id,
            status
        FROM submission_results
        ORDER BY result_id DESC
        LIMIT 10
        """
    ).fetchall()

    for item in results:
        print(dict(item))

finally:
    connection.close()