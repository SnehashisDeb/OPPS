
import re


def validate_required_text(value, max_length=500):
    if not isinstance(value, str):
        return None

    value = value.strip()

    if not value:
        return None

    if len(value) > max_length:
        return None

    return value


def validate_email(email):
    if not isinstance(email, str):
        return False

    email = email.strip()

    if len(email) > 254:
        return False

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


def validate_language(language):
    if not isinstance(language, str):
        return False

    return language.lower() in ("c", "cpp", "python")


def validate_source_code(source_code):
    if not isinstance(source_code, str):
        return False

    if not source_code.strip():
        return False

    if len(source_code) > 50000:
        return False

    return True
