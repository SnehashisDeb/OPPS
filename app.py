
import time
from pathlib import Path
from config import Config
from database import init_db

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)
from flask_wtf.csrf import CSRFProtect

from config import Config
from error_handlers import register_error_handlers

from models.user_model import (
    create_user,
    get_user_by_email,
    verify_password
)

from models.problem_model import (
    add_problem,
    get_all_problems,
    get_problem_by_id,
    update_problem,
    delete_problem,
    get_sample_test_cases
)

from models.test_case_model import (
    add_test_case,
    get_test_cases,
    delete_test_case
)

from models.submission_model import (
    save_submission,
    get_user_submissions,
    get_submission_details
)

from services.judge0_service import (
    get_language_id,
    submit_code,
    get_submission_result
)

from services.submission_service import evaluate_submission


# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

Path("instance").mkdir(exist_ok=True)

app = Flask(__name__)
app.config.from_object(Config)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

csrf = CSRFProtect(app)
register_error_handlers(app)

init_db()
# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def admin_required():
    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


def valid_text(value, maximum_length):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value.strip()) <= maximum_length
    )


def valid_email(email):
    if not isinstance(email, str):
        return False

    email = email.strip()

    return (
        len(email) <= 254
        and "@" in email
        and "." in email.split("@")[-1]
    )


def valid_language(language):
    return language in ("c", "cpp", "python")


# --------------------------------------------------
# HOME AND HEALTH
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "status": "OK",
        "message": "OPPS backend is running"
    }


# --------------------------------------------------
# STUDENT REGISTRATION
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not valid_text(name, 100) or not valid_email(email):
            flash("Please enter a valid name and email address.")
            return redirect(url_for("register"))

        if not isinstance(password, str) or not 8 <= len(password) <= 128:
            flash("Password must contain between 8 and 128 characters.")
            return redirect(url_for("register"))

        if create_user(name, email, password):
            flash("Registration successful! Please log in.")
            return redirect(url_for("login"))

        flash("This email may already be registered.")
        return redirect(url_for("register"))

    return render_template("register.html")


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not valid_email(email) or not password or len(password) > 128:
            flash("Invalid email or password.")
            return redirect(url_for("login"))

        user = get_user_by_email(email)

        if user and verify_password(user["password_hash"], password):

            session.clear()

            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["name"],
        role=session["role"]
    )


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@app.route("/admin/dashboard")
def admin_dashboard():

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    return render_template(
        "admin_dashboard.html",
        name=session["name"]
    )


# --------------------------------------------------
# STUDENT PROBLEM LIST
# --------------------------------------------------

@app.route("/problems")
def student_problems():

    if "user_id" not in session:
        flash("Please log in to view programming problems.")
        return redirect(url_for("login"))

    problems = get_all_problems()

    return render_template(
        "student_problems.html",
        problems=problems
    )


# --------------------------------------------------
# STUDENT PROBLEM DETAILS
# --------------------------------------------------

@app.route("/problems/<int:problem_id>")
def problem_details(problem_id):

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("login"))

    problem = get_problem_by_id(problem_id)

    if not problem:
        flash("Problem not found.")
        return redirect(url_for("student_problems"))

    sample_cases = get_sample_test_cases(problem_id)

    return render_template(
        "problem_details.html",
        problem=problem,
        sample_cases=sample_cases
    )


# --------------------------------------------------
# CODE EDITOR
# --------------------------------------------------

@app.route("/problems/<int:problem_id>/editor")
def code_editor(problem_id):

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("login"))

    problem = get_problem_by_id(problem_id)

    if not problem:
        flash("Problem not found.")
        return redirect(url_for("student_problems"))

    return render_template(
        "code_editor.html",
        problem=problem
    )


# --------------------------------------------------
# RUN CODE WITH CUSTOM INPUT
# --------------------------------------------------

@app.route("/api/run", methods=["POST"])
def run_code():

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid request data."
        }), 400

    language = data.get("language")
    source_code = data.get("source_code")
    custom_input = data.get("custom_input", "")

    if not valid_language(language):
        return jsonify({
            "success": False,
            "message": "Unsupported programming language."
        }), 400

    if not isinstance(source_code, str) or not source_code.strip():
        return jsonify({
            "success": False,
            "message": "Please enter your code."
        }), 400

    if len(source_code) > 100000:
        return jsonify({
            "success": False,
            "message": "Source code is too large."
        }), 400

    if not isinstance(custom_input, str) or len(custom_input) > 10000:
        return jsonify({
            "success": False,
            "message": "Custom input is invalid or too large."
        }), 400

    language_prefixes = {
        "c": "C (",
        "cpp": "C++",
        "python": "Python"
    }

    try:

        language_id = get_language_id(
            language_prefixes[language]
        )

        token = submit_code(
            language_id,
            source_code,
            custom_input
        )

        result = None

        for attempt in range(20):

            result = get_submission_result(token)

            status_id = result.get("status", {}).get("id")

            if status_id not in (1, 2):
                break

            time.sleep(1)

        if result is None:
            raise RuntimeError("No result received from Judge0.")

        status = result.get(
            "status", {}
        ).get("description", "Unknown")

        return jsonify({
            "success": True,
            "status": status,
            "output": result.get("stdout") or "",
            "error": result.get("stderr") or "",
            "compile_output": result.get("compile_output") or "",
            "time": result.get("time"),
            "memory": result.get("memory")
        })

    except Exception:

        app.logger.exception("Judge0 execution failed")

        return jsonify({
            "success": False,
            "message": "Code execution service failed. Please try again."
        }), 502


# --------------------------------------------------
# SUBMIT CODE AGAINST HIDDEN TEST CASES
# --------------------------------------------------

@app.route("/api/submit/<int:problem_id>", methods=["POST"])
def submit_code_route(problem_id):

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid request data."
        }), 400

    language = data.get("language")
    source_code = data.get("source_code")

    if not valid_language(language):
        return jsonify({
            "success": False,
            "message": "Unsupported programming language."
        }), 400

    if not isinstance(source_code, str) or not source_code.strip():
        return jsonify({
            "success": False,
            "message": "Please enter your code."
        }), 400

    if len(source_code) > 100000:
        return jsonify({
            "success": False,
            "message": "Source code is too large."
        }), 400

    problem = get_problem_by_id(problem_id)

    if not problem:
        return jsonify({
            "success": False,
            "message": "Problem not found."
        }), 404

    try:

        result = evaluate_submission(
            problem_id,
            language,
            source_code
        )

        test_results = result.get("results", [])

        statuses = [
            item.get("status", "")
            for item in test_results
        ]

        if "Compilation Error" in statuses:
            verdict = "Compilation Error"

        elif "Time Limit Exceeded" in statuses:
            verdict = "Time Limit Exceeded"

        elif "Runtime Error" in statuses:
            verdict = "Runtime Error"

        elif result.get("total", 0) > 0 and result.get("passed", 0) == result.get("total", 0):
            verdict = "Accepted"

        elif "Processing Timeout" in statuses:
            verdict = "Processing"

        else:
            verdict = "Wrong Answer"

        submission_id = save_submission(
            session["user_id"],
            problem_id,
            language,
            source_code,
            verdict,
            test_results
        )

        return jsonify({
            "success": True,
            "submission_id": submission_id,
            "verdict": verdict,
            "total": result.get("total", 0),
            "executed": result.get("executed", 0),
            "passed": result.get("passed", 0),
            "failed": result.get("failed", 0)
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception("Submission evaluation failed")

        return jsonify({
            "success": False,
            "message": "Unable to evaluate submission. Please try again."
        }), 502


# --------------------------------------------------
# STUDENT SUBMISSION HISTORY
# --------------------------------------------------

@app.route("/submissions")
def submission_history():

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("login"))

    submissions = get_user_submissions(
        session["user_id"]
    )

    return render_template(
        "submission_history.html",
        submissions=submissions
    )


# --------------------------------------------------
# STUDENT SUBMISSION DETAILS
# --------------------------------------------------

@app.route("/submissions/<int:submission_id>")
def submission_details(submission_id):

    if "user_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("login"))

    details = get_submission_details(
        submission_id,
        session["user_id"]
    )

    if details is None:
        flash("Submission not found.")
        return redirect(url_for("submission_history"))

    return render_template(
        "submission_details.html",
        submission=details["submission"],
        results=details["results"]
    )


# --------------------------------------------------
# ADMIN PROBLEM MANAGEMENT
# --------------------------------------------------

@app.route("/admin/problems")
def admin_problems():

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    problems = get_all_problems()

    return render_template(
        "admin_problems.html",
        problems=problems
    )


# --------------------------------------------------
# ADD PROBLEM
# --------------------------------------------------

@app.route("/admin/problems/add", methods=["GET", "POST"])
def add_problem_route():

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        difficulty = request.form.get("difficulty", "").strip()
        constraints = request.form.get("constraints", "").strip()

        if not valid_text(title, 150) or not valid_text(description, 5000):
            flash("Please enter a valid title and description.")
            return redirect(url_for("add_problem_route"))

        if difficulty not in ("Easy", "Medium", "Hard"):
            flash("Please select a valid difficulty.")
            return redirect(url_for("add_problem_route"))

        if len(constraints) > 2000:
            flash("Constraints are too long.")
            return redirect(url_for("add_problem_route"))

        if add_problem(title, description, difficulty, constraints):
            flash("Problem added successfully!")
            return redirect(url_for("admin_problems"))

        flash("Could not add the problem.")

    return render_template(
        "problem_form.html",
        page_title="Add Programming Problem",
        problem=None
    )


# --------------------------------------------------
# EDIT PROBLEM
# --------------------------------------------------

@app.route("/admin/problems/edit/<int:problem_id>", methods=["GET", "POST"])
def edit_problem_route(problem_id):

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    problem = get_problem_by_id(problem_id)

    if not problem:
        flash("Problem not found.")
        return redirect(url_for("admin_problems"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        difficulty = request.form.get("difficulty", "").strip()
        constraints = request.form.get("constraints", "").strip()

        if not valid_text(title, 150) or not valid_text(description, 5000):
            flash("Please enter a valid title and description.")
            return redirect(url_for(
                "edit_problem_route",
                problem_id=problem_id
            ))

        if difficulty not in ("Easy", "Medium", "Hard"):
            flash("Please select a valid difficulty.")
            return redirect(url_for(
                "edit_problem_route",
                problem_id=problem_id
            ))

        if len(constraints) > 2000:
            flash("Constraints are too long.")
            return redirect(url_for(
                "edit_problem_route",
                problem_id=problem_id
            ))

        if update_problem(
            problem_id,
            title,
            description,
            difficulty,
            constraints
        ):
            flash("Problem updated successfully!")
            return redirect(url_for("admin_problems"))

        flash("Could not update the problem.")

    return render_template(
        "problem_form.html",
        page_title="Edit Programming Problem",
        problem=problem
    )


# --------------------------------------------------
# DELETE PROBLEM
# --------------------------------------------------

@app.route("/admin/problems/delete/<int:problem_id>", methods=["POST"])
def delete_problem_route(problem_id):

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    if delete_problem(problem_id):
        flash("Problem deleted successfully!")
    else:
        flash("Problem could not be deleted or was not found.")

    return redirect(url_for("admin_problems"))


# --------------------------------------------------
# ADMIN TEST CASE MANAGEMENT
# --------------------------------------------------

@app.route("/admin/problems/<int:problem_id>/test-cases")
def admin_test_cases(problem_id):

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    problem = get_problem_by_id(problem_id)

    if not problem:
        flash("Problem not found.")
        return redirect(url_for("admin_problems"))

    test_cases = get_test_cases(problem_id)

    return render_template(
        "admin_test_cases.html",
        problem=problem,
        test_cases=test_cases
    )


# --------------------------------------------------
# ADD TEST CASE
# --------------------------------------------------

@app.route(
    "/admin/problems/<int:problem_id>/test-cases/add",
    methods=["GET", "POST"]
)
def add_test_case_route(problem_id):

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    problem = get_problem_by_id(problem_id)

    if not problem:
        flash("Problem not found.")
        return redirect(url_for("admin_problems"))

    if request.method == "POST":

        input_data = request.form.get("input", "")
        expected_output = request.form.get("expected_output", "")
        case_type = request.form.get("case_type", "")

        if not isinstance(input_data, str) or not isinstance(expected_output, str):
            flash("Invalid test case data.")
            return redirect(url_for(
                "add_test_case_route",
                problem_id=problem_id
            ))

        if len(input_data) > 10000 or len(expected_output) > 10000:
            flash("Test case input or output is too large.")
            return redirect(url_for(
                "add_test_case_route",
                problem_id=problem_id
            ))

        if not input_data.strip() or not expected_output.strip():
            flash("Input and expected output are required.")
            return redirect(url_for(
                "add_test_case_route",
                problem_id=problem_id
            ))

        if case_type not in ("sample", "hidden"):
            flash("Please select a valid test case type.")
            return redirect(url_for(
                "add_test_case_route",
                problem_id=problem_id
            ))

        is_sample = 1 if case_type == "sample" else 0

        if add_test_case(
            problem_id,
            input_data,
            expected_output,
            is_sample
        ):
            flash("Test case added successfully!")
            return redirect(url_for(
                "admin_test_cases",
                problem_id=problem_id
            ))

        flash("Could not add the test case.")

    return render_template(
        "test_case_form.html",
        problem=problem
    )


# --------------------------------------------------
# DELETE TEST CASE
# --------------------------------------------------

@app.route("/admin/test-cases/delete/<int:test_id>", methods=["POST"])
def delete_test_case_route(test_id):

    if not admin_required():
        flash("Admin access required.")
        return redirect(url_for("login"))

    if delete_test_case(test_id):
        flash("Test case deleted successfully!")
    else:
        flash("Test case not found or could not be deleted.")

    return redirect(url_for("admin_problems"))


# --------------------------------------------------
# START THE APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
