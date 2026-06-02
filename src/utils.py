from __future__ import annotations

import math

import pandas as pd


def format_compact_number(value: float | int | None) -> str:
    """Format large numbers as compact dashboard values."""
    if value is None:
        return "0"

    value = float(value)
    abs_value = abs(value)

    if abs_value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if abs_value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if abs_value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return f"{value:,.2f}"


def format_percentage(value: float | int | None) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    return f"{float(value):.2f}%"


def format_integer(value: float | int | None) -> str:
    if value is None:
        return "0"
    return f"{int(round(float(value))):,}"


def format_decimal(value: float | int | None) -> str:
    if value is None:
        return "0.00"
    return f"{float(value):,.2f}"


def to_csv_download(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")
