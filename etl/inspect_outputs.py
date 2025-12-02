import pandas as pd
from pathlib import Path

BASE = Path(r"C:\Users\josea\Downloads (2)\Technical Interview - Data engineer")

def inspect_parquet():
    parquet_path = BASE / "outputs" / "clean_data.parquet"
    
    print("=== Inspecting clean_data.parquet ===\n")
    
    df = pd.read_parquet(parquet_path)
    
    print("Shape (rows, columns):")
    print(df.shape)
    
    print("\nColumns:")
    print(list(df.columns))
    
    print("\nSample rows:")
    print(df.head(10).to_string(index=False))
    
    print("\nNull counts per column:")
    print(df.isnull().sum())


def inspect_validation_errors():
    csv_path = BASE / "outputs" / "validation_errors.csv"
    
    print("\n=== Inspecting validation_errors.csv ===\n")
    
    try:
        df = pd.read_csv(csv_path)
        if df.empty:
            print("File is empty. No validation errors — all records passed validation.")
        else:
            print(df)
    except Exception as e:
        print("Could not read validation_errors.csv:", e)


if __name__ == "__main__":
    inspect_parquet()
    inspect_validation_errors()
