import pandas as pd
import json
import re
from pathlib import Path
from datetime import datetime
from helpers import clean_email, extract_structured_notes, validate_row
from enrichment_mock import enrich_with_api

# Ajusta esto según tu ruta local
BASE = Path(r"C:\Users\josea\Downloads (2)\Technical Interview - Data engineer")


def load_data():
    employees = pd.read_csv(BASE / "data" / "employees_raw.csv")
    plans = pd.read_csv(BASE / "data" / "plans_raw.csv")
    claims = pd.read_csv(BASE / "data" / "claims_raw.csv")

    with open(BASE / "data" / "company_lookup.json") as f:
        lookup = json.load(f)

    with open(BASE / "data" / "api_mock.json") as f:
        api_mock = json.load(f)

    return employees, plans, claims, lookup, api_mock


def process():
    employees, plans, claims, lookup, api_mock = load_data()

    # --- Deduplicación ---
    employees = employees.drop_duplicates()
    plans = plans.drop_duplicates()
    claims = claims.drop_duplicates()

    # --- Convertir fechas ---
    for df in (employees, plans, claims):
        for col in df.columns:
            if "date" in col.lower():
                df[col] = pd.to_datetime(df[col], errors="coerce")

    # --- Normalizar campo EIN ---
    # Tu CSV contiene company_ein → lo renombramos a ein
    if "company_ein" in employees.columns:
        employees = employees.rename(columns={"company_ein": "ein"})

    employees["ein"] = employees["ein"].astype(str).str.strip()

    # --- Emails limpios ---
    employees["email_clean"] = employees["email"].apply(clean_email)

    # --- Extraer datos estructurados de notes ---
    employees = employees.join(
        employees["notes"].apply(extract_structured_notes)
    )

    # --- Inferencia EIN cuando falta ---
    def infer_ein(email):
        if pd.isna(email) or "@" not in email:
            return None
        domain = email.split("@")[-1]
        return lookup.get(domain)

    def infer_ein_if_missing(row):
        if pd.notna(row["ein"]) and row["ein"] not in ["", "nan", "None"]:
            return row["ein"]
        return infer_ein(row["email_clean"])

    employees["ein"] = employees.apply(infer_ein_if_missing, axis=1)
    employees["ein"] = employees["ein"].astype(str).str.strip()

    # --- Validación de filas ---
    errors = []
    valid_rows = []

    for idx, row in employees.iterrows():
        row_errors = validate_row(row)
        if row_errors:
            for err in row_errors:
                errors.append({
                    "row_id": idx,
                    "field": err[0],
                    "error_reason": err[1]
                })
        else:
            valid_rows.append(row)

    errors_df = pd.DataFrame(errors)
    errors_df.to_csv(BASE / "outputs" / "validation_errors.csv", index=False)

    cleaned = pd.DataFrame(valid_rows)

    # --- Enriquecimiento ---
    cleaned = enrich_with_api(cleaned, api_mock)

    # --- Output final ---
    cleaned.to_parquet(BASE / "outputs" / "clean_data.parquet", index=False)

    print(
        f"Processed: {len(employees)} | "
        f"Valid: {len(cleaned)} | Errors: {len(errors)}"
    )


if __name__ == "__main__":
    process()
