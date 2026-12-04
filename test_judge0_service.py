import time
from services.judge0_service import (
    get_language_id,
    submit_code,
    get_submission_result
)

try:
    language_id = get_language_id("Python")

    source_code = """
name = input()
print("Hello", name)
"""

    custom_input = "OPPS Student"

    print("Submitting code to Judge0...")

    token = submit_code(
        language_id,
        source_code,
        custom_input
    )

    print("Submission token received.")

    for attempt in range(20):
        result = get_submission_result(token)

        status = result.get("status", {}).get("description")

        print("Status:", status)

        if status not in ("In Queue", "Processing"):
            print("\nExecution result:")
            print("Output:", result.get("stdout"))
            print("Error:", result.get("stderr"))
            print("Compile output:", result.get("compile_output"))
            break

        time.sleep(1)

    else:
        print("Execution is taking longer than expected.")

except Exception as error:
    print("Test failed:", error)