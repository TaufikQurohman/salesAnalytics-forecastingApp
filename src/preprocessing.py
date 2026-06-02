from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class CleaningReport:
    original_rows: int
    cleaned_rows: int
    duplicate_rows_removed: int
    invalid_required_rows_removed: int
    invalid_date_rows: int
    invalid_sales_rows: int
    invalid_date_rows_removed: int
    invalid_sales_rows_removed: int


def validate_required_columns(
    df: pd.DataFrame,
    date_col: str | None,
    sales_col: str | None,
) -> list[str]:
    """Validate required column mapping and return error messages."""
    errors: list[str] = []

    if df.empty:
        errors.append("Data kosong.")

    if not date_col or date_col not in df.columns:
        errors.append("Kolom tanggal wajib dipilih dan harus ada di data.")

    if not sales_col or sales_col not in df.columns:
        errors.append("Kolom sales/revenue wajib dipilih dan harus ada di data.")

    return errors


def clean_sales_data(
    df: pd.DataFrame,
    date_col: str,
    sales_col: str,
    quantity_col: str | None = None,
) -> tuple[pd.DataFrame, CleaningReport]:
    """Clean sales data with minimal, predictable transformations."""
    original_rows = len(df)
    cleaned = df.copy()

    cleaned[date_col] = pd.to_datetime(cleaned[date_col], errors="coerce", dayfirst=True)
    cleaned[sales_col] = pd.to_numeric(cleaned[sales_col], errors="coerce")

    if quantity_col and quantity_col in cleaned.columns:
        cleaned[quantity_col] = pd.to_numeric(cleaned[quantity_col], errors="coerce")

    invalid_date_rows = int(cleaned[date_col].isna().sum())
    invalid_sales_rows = int(cleaned[sales_col].isna().sum())

    before_required_drop = len(cleaned)
    cleaned = cleaned.dropna(subset=[date_col, sales_col])
    invalid_required_rows_removed = before_required_drop - len(cleaned)
    invalid_date_rows_removed = invalid_date_rows
    invalid_sales_rows_removed = invalid_sales_rows

    before_duplicates = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    duplicate_rows_removed = before_duplicates - len(cleaned)

    object_columns = cleaned.select_dtypes(include=["object"]).columns
    cleaned[object_columns] = cleaned[object_columns].fillna("Unknown")

    numeric_columns = cleaned.select_dtypes(include=["number"]).columns
    cleaned[numeric_columns] = cleaned[numeric_columns].fillna(0)

    cleaned = cleaned.sort_values(date_col).reset_index(drop=True)

    report = CleaningReport(
        original_rows=original_rows,
        cleaned_rows=len(cleaned),
        duplicate_rows_removed=duplicate_rows_removed,
        invalid_required_rows_removed=invalid_required_rows_removed,
        invalid_date_rows=invalid_date_rows,
        invalid_sales_rows=invalid_sales_rows,
        invalid_date_rows_removed=invalid_date_rows_removed,
        invalid_sales_rows_removed=invalid_sales_rows_removed,
    )

    return cleaned, report
