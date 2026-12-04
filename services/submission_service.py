
import time

from models.test_case_model import get_hidden_test_cases

from services.judge0_service import (
    get_language_id,
    submit_code,
    get_submission_result
)


def normalize_output(output):
    """Normalize line endings and ignore trailing whitespace."""
    return (output or "").replace("\r\n", "\n").rstrip()


def evaluate_submission(problem_id, language, source_code):

    language_prefixes = {
        "c": "C (",
        "cpp": "C++",
        "python": "Python"
    }

    if language not in language_prefixes:
        raise ValueError("Invalid programming language.")

    hidden_cases = get_hidden_test_cases(problem_id)

    if not hidden_cases:
        raise ValueError("No hidden test cases found for this problem.")

    language_id = get_language_id(
        language_prefixes[language]
    )

    results = []

    for case in hidden_cases:

        token = submit_code(
            language_id,
            source_code,
            case["input"]
        )

        result = None

        # Wait for Judge0 to finish execution.
        for attempt in range(30):
            result = get_submission_result(token)

            status_id = result.get("status", {}).get("id")

            if status_id not in [1, 2]:
                break

            time.sleep(1)

        else:
            results.append({
                "test_id": case["test_id"],
                "status": "Processing Timeout",
                "passed": False,
                "actual_output": ""
            })
            continue

        status = result.get(
            "status", {}
        ).get("description", "Unknown")

        actual_output = (
            result.get("stdout")
            or result.get("stderr")
            or result.get("compile_output")
            or ""
        )

        expected_output = case["expected_output"]

        passed = (
            status == "Accepted"
            and normalize_output(actual_output)
            == normalize_output(expected_output)
        )

        if status == "Accepted" and not passed:
            status = "Wrong Answer"

        results.append({
            "test_id": case["test_id"],
            "status": status,
            "passed": passed,
            "actual_output": actual_output
        })

        # Stop executing remaining cases after a compilation error.
        if status == "Compilation Error":
            break

    passed_count = sum(
        1 for item in results if item["passed"]
    )

    return {
        "total": len(hidden_cases),
        "executed": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "results": results
    }
