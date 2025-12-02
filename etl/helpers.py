import re
import pandas as pd

def clean_email(email):
    if pd.isna(email):
        return None
    email = email.strip().lower()
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return None
    return email

def extract_structured_notes(text):
    if pd.isna(text):
        return pd.Series({"note_code": None})
    m = re.search(r"code[:=]\s*(\w+)", text, re.I)
    return pd.Series({"note_code": m.group(1) if m else None})

def validate_row(row):
    errors = []

    if row.get("email_clean") is None:
        errors.append(("email", "Invalid email"))

    if pd.isna(row.get("ein")):
        errors.append(("ein", "Missing EIN"))

    return errors
