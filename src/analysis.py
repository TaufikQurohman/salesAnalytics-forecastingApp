from __future__ import annotations

import pandas as pd


def calculate_kpis(
    df: pd.DataFrame,
    sales_col: str,
    order_col: str | None = None,
    customer_col: str | None = None,
    quantity_col: str | None = None,
) -> dict[str, float | int]:
    """Calculate high-level sales KPIs."""
    total_revenue = float(df[sales_col].sum())
    total_orders = int(df[order_col].nunique()) if order_col and order_col in df.columns else int(len(df))
    average_order_value = total_revenue / total_orders if total_orders else 0

    kpis: dict[str, float | int] = {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "average_order_value": average_order_value,
    }

    if customer_col and customer_col in df.columns:
        kpis["total_customers"] = int(df[customer_col].nunique())

    if quantity_col and quantity_col in df.columns:
        kpis["total_quantity"] = float(df[quantity_col].sum())

    return kpis


def get_monthly_revenue(
    df: pd.DataFrame,
    date_col: str,
    sales_col: str,
) -> pd.DataFrame:
    """Aggregate revenue by month."""
    monthly = (
        df.assign(month=df[date_col].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)[sales_col]
        .sum()
        .rename(columns={sales_col: "revenue"})
        .sort_values("month")
    )

    return monthly


def get_monthly_orders(
    df: pd.DataFrame,
    date_col: str,
    order_col: str | None = None,
) -> pd.DataFrame:
    """Aggregate order count by month."""
    grouped = df.assign(month=df[date_col].dt.to_period("M").dt.to_timestamp())

    if order_col and order_col in df.columns:
        monthly = grouped.groupby("month", as_index=False)[order_col].nunique()
        monthly = monthly.rename(columns={order_col: "orders"})
    else:
        monthly = grouped.groupby("month", as_index=False).size()
        monthly = monthly.rename(columns={"size": "orders"})

    return monthly.sort_values("month")


def get_top_items(
    df: pd.DataFrame,
    group_col: str | None,
    sales_col: str,
    limit: int = 10,
) -> pd.DataFrame:
    """Return top items by revenue for a selected dimension."""
    if not group_col or group_col not in df.columns:
        return pd.DataFrame(columns=["name", "revenue"])

    top_items = (
        df.groupby(group_col, as_index=False)[sales_col]
        .sum()
        .rename(columns={group_col: "name", sales_col: "revenue"})
        .sort_values("revenue", ascending=False)
        .head(limit)
    )

    return top_items


def get_group_summary(
    df: pd.DataFrame,
    group_col: str | None,
    sales_col: str,
    order_col: str | None = None,
    limit: int | None = None,
) -> pd.DataFrame:
    """Summarize revenue and orders for one dimension."""
    if not group_col or group_col not in df.columns:
        return pd.DataFrame(columns=["name", "total_revenue", "total_orders"])

    grouped = df.groupby(group_col)
    if order_col and order_col in df.columns:
        summary = grouped.agg(
            total_revenue=(sales_col, "sum"),
            total_orders=(order_col, "nunique"),
        )
    else:
        summary = grouped.agg(
            total_revenue=(sales_col, "sum"),
            total_orders=(sales_col, "size"),
        )

    summary = (
        summary.reset_index()
        .rename(columns={group_col: "name"})
        .sort_values("total_revenue", ascending=False)
    )

    if limit:
        summary = summary.head(limit)

    return summary


def get_missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing value counts and percentages."""
    if df.empty:
        return pd.DataFrame(columns=["column", "missing_count", "missing_percent"])

    summary = pd.DataFrame(
        {
            "column": df.columns,
            "missing_count": df.isna().sum().to_numpy(),
            "missing_percent": (df.isna().mean() * 100).to_numpy(),
        }
    )
    return summary.sort_values("missing_count", ascending=False)


def get_dtype_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return data type summary for preview tab."""
    return pd.DataFrame(
        {
            "column": df.columns,
            "dtype": [str(dtype) for dtype in df.dtypes],
            "non_null_count": df.notna().sum().to_numpy(),
        }
    )
