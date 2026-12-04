
from models.problem_model import (
    add_problem,
    get_all_problems,
    get_problem_by_id,
    update_problem,
    delete_problem
)

print("1. Testing problem creation")

result = add_problem(
    "Add Two Numbers",
    "Write a program to add two integers.",
    "Easy",
    "The input contains two integers."
)

if result:
    print("Problem added successfully!")

    problems = get_all_problems()
    problem_id = problems[0]["problem_id"]

    print("\n2. Testing problem retrieval")
    problem = get_problem_by_id(problem_id)

    if problem:
        print("Problem found:", problem["title"])

    print("\n3. Testing problem update")
    result = update_problem(
        problem_id,
        "Add Two Integers",
        "Write a program to add two integers and print their sum.",
        "Easy",
        "The input contains two integers."
    )
    print("Update successful!" if result else "Update failed!")

    print("\n4. Testing problem deletion")
    result = delete_problem(problem_id)
    print("Deletion successful!" if result else "Deletion failed!")

    print("\n5. Checking remaining problems")
    print("Total problems:", len(get_all_problems()))

else:
    print("Problem creation failed!")
