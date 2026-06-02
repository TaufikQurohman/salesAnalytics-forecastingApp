from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis import (
    calculate_kpis,
    get_dtype_summary,
    get_group_summary,
    get_missing_value_summary,
    get_monthly_orders,
    get_monthly_revenue,
    get_top_items,
)
from src.data_loader import get_column_options, load_default_data, load_uploaded_file
from src.forecasting import forecast_revenue
from src.preprocessing import clean_sales_data, validate_required_columns
from src.recommendation import build_insight_summary_text, generate_insights, generate_recommendations
from src.utils import (
    format_compact_number,
    format_decimal,
    format_integer,
    format_percentage,
    to_csv_download,
)


st.set_page_config(page_title="Sales Analytics & Forecasting App", layout="wide")

OPTION_NONE = "Tidak digunakan"
ACCENT = "#2563EB"
SECONDARY = "#10B981"
WARNING = "#F59E0B"
DANGER = "#EF4444"
TEXT_MAIN = "#111827"
TEXT_SECONDARY = "#6B7280"


def apply_custom_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: #F5F7FA;
            color: #111827;
        }
        [data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid #E5E7EB;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p {
            color: #111827 !important;
        }
        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] textarea,
        [data-testid="stSidebar"] div[data-baseweb="select"] *,
        [data-testid="stSidebar"] div[data-baseweb="input"] *,
        [data-testid="stSidebar"] div[data-baseweb="slider"] * {
            color: #111827 !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div,
        [data-testid="stSidebar"] div[data-baseweb="input"] > div {
            background: #F9FAFB !important;
            border-color: #D1D5DB !important;
            border-radius: 10px !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div:hover,
        [data-testid="stSidebar"] div[data-baseweb="input"] > div:hover {
            border-color: #2563EB !important;
        }
        [data-testid="stSidebar"] [data-baseweb="tag"],
        [data-testid="stSidebar"] [data-baseweb="tag"] > div,
        [data-testid="stSidebar"] [data-baseweb="tag"] > span {
            background: #DBEAFE !important;
            background-color: #DBEAFE !important;
            border: 1px solid #BFDBFE !important;
            border-radius: 999px !important;
        }
        [data-testid="stSidebar"] [data-baseweb="tag"] *,
        [data-testid="stSidebar"] [data-baseweb="tag"] span {
            color: #1D4ED8 !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="tag"] svg {
            color: #1D4ED8 !important;
            fill: #1D4ED8 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="tag"]:hover,
        [data-testid="stSidebar"] [data-baseweb="tag"]:hover > div,
        [data-testid="stSidebar"] [data-baseweb="tag"]:hover > span {
            background: #BFDBFE !important;
            background-color: #BFDBFE !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] input {
            background: #F9FAFB !important;
            color: #111827 !important;
            border-color: #D1D5DB !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] div[data-baseweb="input"] > div {
            background: #F9FAFB !important;
            border-color: #D1D5DB !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] svg,
        [data-testid="stSidebar"] div[data-baseweb="slider"] svg {
            color: #6B7280 !important;
            fill: #6B7280 !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="slider"] div {
            border-color: #2563EB !important;
        }
        [data-testid="stSidebar"] [role="slider"] {
            background: #2563EB !important;
            border-color: #2563EB !important;
            box-shadow: none !important;
        }
        [data-testid="stFileUploader"] section {
            background: #F9FAFB !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] section * {
            color: #111827 !important;
        }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] small,
        [data-testid="stSidebar"] [data-testid="stFileUploader"] span {
            color: #374151 !important;
        }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button {
            background: #2563EB !important;
            color: #FFFFFF !important;
            border: 1px solid #2563EB !important;
            border-radius: 8px !important;
        }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button * {
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: #111827 !important;
        }
        .sidebar-brand {
            border-bottom: 1px solid #E5E7EB;
            padding: 4px 0 16px 0;
            margin-bottom: 18px;
        }
        .sidebar-brand-title {
            color: #111827;
            font-size: 22px;
            font-weight: 800;
            line-height: 1.1;
            margin: 0;
        }
        .sidebar-brand-subtitle {
            color: #2563EB;
            font-size: 13px;
            font-weight: 700;
            margin-top: 4px;
        }
        .app-header {
            background: linear-gradient(135deg, #FFFFFF 0%, #EEF4FF 100%);
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 26px 30px;
            box-shadow: 0 10px 28px rgba(17, 24, 39, 0.06);
            margin-bottom: 18px;
        }
        .app-title {
            color: #111827;
            font-size: 34px;
            line-height: 1.15;
            font-weight: 800;
            margin: 0 0 8px 0;
        }
        .app-subtitle {
            color: #6B7280;
            font-size: 16px;
            margin: 0 0 14px 0;
        }
        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .badge {
            background: #DBEAFE;
            color: #1D4ED8;
            border-radius: 999px;
            padding: 5px 10px;
            font-size: 12px;
            font-weight: 700;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 8px 22px rgba(17, 24, 39, 0.06);
            min-height: 118px;
        }
        .kpi-label {
            color: #6B7280;
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .kpi-value {
            color: #111827;
            font-size: 28px;
            font-weight: 800;
            letter-spacing: 0;
        }
        .section-note {
            color: #6B7280;
            font-size: 13px;
            margin-top: -6px;
            margin-bottom: 12px;
        }
        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 14px 16px;
            box-shadow: 0 8px 22px rgba(17, 24, 39, 0.05);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def exact_default(columns: list[str], preferred_name: str, optional: bool = False) -> str:
    normalized = {column.lower(): column for column in columns}
    selected = normalized.get(preferred_name.lower())
    if selected:
        return selected
    return OPTION_NONE if optional else (columns[0] if columns else OPTION_NONE)


def column_selectbox(
    label: str,
    columns: list[str],
    default_value: str | None = None,
    optional: bool = False,
) -> str | None:
    options = [OPTION_NONE, *columns] if optional else columns
    if not options:
        return None

    index = options.index(default_value) if default_value in options else 0
    selected = st.sidebar.selectbox(label, options=options, index=index)
    return None if selected == OPTION_NONE else selected


def kpi_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def base_fig(fig):
    fig.update_layout(
        template="plotly_white",
        height=420,
        margin=dict(l=20, r=20, t=45, b=35),
        font=dict(color=TEXT_MAIN),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E5E7EB")
    fig.update_yaxes(showgrid=True, gridcolor="#E5E7EB")
    return fig


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = ACCENT):
    fig = px.bar(df, x=x, y=y, orientation="h", title=title, text=x, color_discrete_sequence=[color])
    fig.update_traces(texttemplate="%{x:.3s}", textposition="outside", hovertemplate="%{y}<br>Revenue: %{x:,.2f}<extra></extra>")
    fig.update_layout(yaxis=dict(autorange="reversed"))
    return base_fig(fig)


def format_revenue_table(df: pd.DataFrame, revenue_cols: list[str]) -> pd.DataFrame:
    display_df = df.copy()
    for column in revenue_cols:
        if column in display_df.columns:
            display_df[column] = display_df[column].map(format_decimal)
    if "total_orders" in display_df.columns:
        display_df["total_orders"] = display_df["total_orders"].map(format_integer)
    return display_df


def filter_data(
    df: pd.DataFrame,
    date_col: str,
    region_col: str | None,
    category_col: str | None,
    segment_col: str | None,
) -> pd.DataFrame:
    """Apply sidebar filters to cleaned sales data."""
    filtered = df.copy()

    with st.sidebar:
        st.header("Filter Data")

        min_date = filtered[date_col].min().date()
        max_date = filtered[date_col].max().date()
        selected_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

        if isinstance(selected_range, tuple) and len(selected_range) == 2:
            start_date, end_date = selected_range
            filtered = filtered[
                (filtered[date_col].dt.date >= start_date)
                & (filtered[date_col].dt.date <= end_date)
            ]
        else:
            st.info("Pilih tanggal awal dan akhir untuk mengaktifkan date range filter.")

        if region_col and region_col in filtered.columns:
            options = sorted(filtered[region_col].dropna().astype(str).unique())
            selected = st.multiselect("Region", options=options, default=options)
            if selected:
                filtered = filtered[filtered[region_col].astype(str).isin(selected)]

        if category_col and category_col in filtered.columns:
            options = sorted(filtered[category_col].dropna().astype(str).unique())
            selected = st.multiselect("Category", options=options, default=options)
            if selected:
                filtered = filtered[filtered[category_col].astype(str).isin(selected)]

        if segment_col and segment_col in filtered.columns:
            options = sorted(filtered[segment_col].dropna().astype(str).unique())
            selected = st.multiselect("Segment", options=options, default=options)
            if selected:
                filtered = filtered[filtered[segment_col].astype(str).isin(selected)]

    return filtered


def detect_monthly_anomalies(monthly_sales: pd.DataFrame) -> pd.DataFrame:
    """Detect simple revenue spike/drop anomalies from monthly percentage change."""
    if len(monthly_sales) < 4:
        return pd.DataFrame(columns=["month", "revenue", "pct_change", "anomaly_type"])

    anomalies = monthly_sales.copy().sort_values("month")
    anomalies["pct_change"] = anomalies["revenue"].pct_change() * 100
    valid_change = anomalies["pct_change"].dropna()

    if valid_change.empty or valid_change.std() == 0:
        return pd.DataFrame(columns=["month", "revenue", "pct_change", "anomaly_type"])

    threshold = valid_change.abs().mean() + valid_change.abs().std()
    anomalies = anomalies[anomalies["pct_change"].abs() > threshold].copy()
    anomalies["anomaly_type"] = anomalies["pct_change"].apply(lambda value: "spike" if value > 0 else "drop")
    return anomalies[["month", "revenue", "pct_change", "anomaly_type"]]


def build_forecast_interpretation(forecast_growth: float) -> str:
    """Return a short business interpretation for forecast growth."""
    if forecast_growth > 0:
        return (
            "Revenue diprediksi meningkat pada periode forecast. Tindak lanjut yang disarankan: "
            "pastikan stok produk utama aman, pertahankan campaign yang efektif, dan prioritaskan region dengan performa kuat."
        )

    if forecast_growth < 0:
        return (
            "Revenue diprediksi menurun pada periode forecast. Tindak lanjut yang disarankan: "
            "evaluasi produk dan region yang melemah, siapkan promo terarah, dan pantau bulan dengan penurunan tajam."
        )

    return (
        "Revenue diprediksi relatif stabil. Tindak lanjut yang disarankan: "
        "uji strategi upsell, bundling, atau campaign ringan untuk mendorong pertumbuhan tambahan."
    )


apply_custom_css()

st.markdown(
    """
    <div class="app-header">
        <h1 class="app-title">Sales Analytics & Forecasting App</h1>
        <p class="app-subtitle">Upload sales data, explore insights, and forecast future revenue automatically.</p>
        <div class="badge-row">
            <span class="badge">Python</span>
            <span class="badge">Streamlit</span>
            <span class="badge">Machine Learning</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-title">Sales Analytics</div>
            <div class="sidebar-brand-subtitle">Forecasting App</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.header("Data")
    uploaded_file = st.file_uploader("Upload CSV/XLSX", type=["csv", "xlsx", "xls"])
    forecast_periods = st.slider("Forecast period (bulan)", min_value=1, max_value=12, value=3)

try:
    if uploaded_file is not None:
        raw_df = load_uploaded_file(uploaded_file)
        data_source = uploaded_file.name
    else:
        raw_df = load_default_data()
        data_source = "dataset/train.csv"
except Exception as error:
    st.error(f"Gagal membaca data: {error}")
    st.stop()

if raw_df.empty:
    st.warning("Data kosong. Upload file lain atau periksa dataset default.")
    st.stop()

columns = get_column_options(raw_df)

with st.sidebar:
    st.header("Mapping Kolom")
    date_col = column_selectbox("Date column", columns, exact_default(columns, "Order Date"))
    revenue_col = column_selectbox("Revenue column", columns, exact_default(columns, "Sales"))
    product_col = column_selectbox("Product column", columns, exact_default(columns, "Product Name", True), True)
    category_col = column_selectbox("Category column", columns, exact_default(columns, "Category", True), True)
    subcategory_col = column_selectbox("Sub-category column", columns, exact_default(columns, "Sub-Category", True), True)
    region_col = column_selectbox("Region column", columns, exact_default(columns, "Region", True), True)
    segment_col = column_selectbox("Segment column", columns, exact_default(columns, "Segment", True), True)
    state_col = column_selectbox("State column", columns, exact_default(columns, "State", True), True)
    city_col = column_selectbox("City column", columns, exact_default(columns, "City", True), True)
    customer_col = column_selectbox("Customer column", columns, exact_default(columns, "Customer ID", True), True)
    order_col = column_selectbox("Order column", columns, exact_default(columns, "Order ID", True), True)
    quantity_col = column_selectbox("Quantity column", columns, exact_default(columns, "Quantity", True), True)

validation_errors = validate_required_columns(raw_df, date_col, revenue_col)
if validation_errors:
    for error in validation_errors:
        st.error(error)
    st.stop()

try:
    clean_df, cleaning_report = clean_sales_data(raw_df, date_col, revenue_col, quantity_col)
except Exception as error:
    st.error(f"Gagal membersihkan data: {error}")
    st.stop()

if clean_df.empty:
    st.warning("Tidak ada data valid setelah cleaning. Periksa mapping kolom tanggal dan revenue.")
    st.stop()

filtered_df = filter_data(clean_df, date_col, region_col, category_col, segment_col)

if filtered_df.empty:
    st.warning("Tidak ada data setelah filter diterapkan. Ubah pilihan filter di sidebar.")
    st.stop()

kpis = calculate_kpis(filtered_df, revenue_col, order_col, customer_col, quantity_col)
monthly_sales = get_monthly_revenue(filtered_df, date_col, revenue_col)
monthly_orders = get_monthly_orders(filtered_df, date_col, order_col)
monthly_anomalies = detect_monthly_anomalies(monthly_sales)

top_product = get_top_items(filtered_df, product_col, revenue_col)
top_category = get_top_items(filtered_df, category_col, revenue_col)
top_subcategory = get_top_items(filtered_df, subcategory_col, revenue_col)
top_region = get_top_items(filtered_df, region_col, revenue_col)
top_segment = get_top_items(filtered_df, segment_col, revenue_col)
top_state = get_top_items(filtered_df, state_col, revenue_col)
top_city = get_top_items(filtered_df, city_col, revenue_col)

product_summary = get_group_summary(filtered_df, product_col, revenue_col, order_col, limit=50)
region_summary = get_group_summary(filtered_df, region_col, revenue_col, order_col)
segment_summary = get_group_summary(filtered_df, segment_col, revenue_col, order_col)

forecast_result = forecast_revenue(monthly_sales, periods=forecast_periods)
forecast_df = forecast_result.forecast
forecast_growth = 0.0
forecast_interpretation = "Forecast belum tersedia karena data revenue bulanan belum cukup."

if not forecast_df.empty:
    forecast_next_value = float(forecast_df["forecast_revenue"].iloc[0])
    forecast_last_value = float(forecast_df["forecast_revenue"].iloc[-1])
    forecast_growth = ((forecast_last_value - forecast_next_value) / forecast_next_value) * 100 if forecast_next_value else 0
    forecast_interpretation = build_forecast_interpretation(forecast_growth)

insights = generate_insights(monthly_sales, top_product, top_category, top_region, forecast_df)
recommendations = generate_recommendations(kpis, monthly_sales, top_product, top_category, top_region)
insight_summary_text = build_insight_summary_text(insights, recommendations)
insight_summary_text += f"\n\nForecast Interpretation:\n- {forecast_interpretation}"

if not monthly_anomalies.empty:
    anomaly_lines = [
        f"- {row.month:%b %Y}: {row.anomaly_type} ({row.pct_change:.2f}%)"
        for row in monthly_anomalies.itertuples(index=False)
    ]
    insight_summary_text += "\n\nMonthly Revenue Anomalies:\n" + "\n".join(anomaly_lines)

st.caption(f"Sumber data: {data_source} | Baris setelah filter: {format_integer(len(filtered_df))}")

tab_overview, tab_product, tab_region, tab_forecast, tab_recommendation, tab_preview = st.tabs(
    [
        "Overview",
        "Product Analysis",
        "Region & Segment",
        "Forecasting",
        "Business Recommendation",
        "Data Preview",
    ]
)

with tab_overview:
    kpi_cols = st.columns(4)
    with kpi_cols[0]:
        kpi_card("Total Revenue", format_compact_number(kpis["total_revenue"]))
    with kpi_cols[1]:
        kpi_card("Total Orders", format_integer(kpis["total_orders"]))
    with kpi_cols[2]:
        kpi_card("Average Order Value", format_decimal(kpis["average_order_value"]))
    with kpi_cols[3]:
        kpi_card("Total Customers", format_integer(kpis.get("total_customers", 0)))

    st.subheader("Revenue Bulanan")
    revenue_fig = px.line(
        monthly_sales,
        x="month",
        y="revenue",
        markers=True,
        labels={"month": "Bulan", "revenue": "Revenue"},
        color_discrete_sequence=[ACCENT],
    )
    revenue_fig.update_traces(hovertemplate="%{x|%b %Y}<br>Revenue: %{y:,.2f}<extra></extra>")
    st.plotly_chart(base_fig(revenue_fig), width="stretch")

    st.subheader("Jumlah Order Bulanan")
    order_fig = px.bar(
        monthly_orders,
        x="month",
        y="orders",
        labels={"month": "Bulan", "orders": "Orders"},
        color_discrete_sequence=[SECONDARY],
    )
    order_fig.update_traces(hovertemplate="%{x|%b %Y}<br>Orders: %{y:,.0f}<extra></extra>")
    st.plotly_chart(base_fig(order_fig), width="stretch")

    st.subheader("Anomaly Revenue Bulanan")
    if monthly_anomalies.empty:
        st.info("Tidak ada anomaly ekstrem pada revenue bulanan berdasarkan filter saat ini.")
    else:
        anomaly_display = monthly_anomalies.copy()
        anomaly_display["month"] = anomaly_display["month"].dt.strftime("%b %Y")
        anomaly_display["revenue"] = anomaly_display["revenue"].map(format_decimal)
        anomaly_display["pct_change"] = anomaly_display["pct_change"].map(format_percentage)
        st.dataframe(anomaly_display, width="stretch", hide_index=True)

    with st.expander("Ringkasan Cleaning Data"):
        cleaning_summary = pd.DataFrame(
            [
                {"metric": "baris_awal", "value": cleaning_report.original_rows},
                {"metric": "duplikat_dihapus", "value": cleaning_report.duplicate_rows_removed},
                {"metric": "tanggal_invalid_dihapus", "value": cleaning_report.invalid_date_rows_removed},
                {"metric": "sales_invalid_dihapus", "value": cleaning_report.invalid_sales_rows_removed},
                {"metric": "baris_bersih", "value": cleaning_report.cleaned_rows},
            ]
        )
        st.dataframe(cleaning_summary, width="stretch", hide_index=True)

with tab_product:
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("Top 10 Product by Revenue")
        if top_product.empty:
            st.info("Kolom product tidak tersedia atau tidak dipilih.")
        else:
            st.plotly_chart(bar_chart(top_product, "revenue", "name", "Top Product", ACCENT), width="stretch")

        st.subheader("Revenue by Category")
        if top_category.empty:
            st.info("Kolom category tidak tersedia atau tidak dipilih.")
        else:
            category_fig = px.bar(
                top_category,
                x="name",
                y="revenue",
                text="revenue",
                labels={"name": "Category", "revenue": "Revenue"},
                color_discrete_sequence=[SECONDARY],
            )
            category_fig.update_traces(texttemplate="%{y:.3s}", textposition="outside")
            st.plotly_chart(base_fig(category_fig), width="stretch")

    with col_right:
        st.subheader("Top 10 Sub-Category by Revenue")
        if top_subcategory.empty:
            st.info("Kolom sub-category tidak tersedia atau tidak dipilih.")
        else:
            st.plotly_chart(bar_chart(top_subcategory, "revenue", "name", "Top Sub-Category", WARNING), width="stretch")

    st.subheader("Tabel Ringkasan Produk")
    if product_summary.empty:
        st.info("Ringkasan produk belum tersedia.")
    else:
        st.dataframe(
            format_revenue_table(product_summary.rename(columns={"name": "product_name"}), ["total_revenue"]),
            width="stretch",
            hide_index=True,
        )

with tab_region:
    region_col_1, region_col_2 = st.columns(2)
    with region_col_1:
        st.subheader("Revenue by Region")
        if top_region.empty:
            st.info("Kolom region tidak tersedia atau tidak dipilih.")
        else:
            region_fig = px.pie(top_region, names="name", values="revenue", hole=0.45, color_discrete_sequence=[ACCENT, SECONDARY, WARNING, DANGER])
            region_fig.update_layout(template="plotly_white", height=420, margin=dict(l=20, r=20, t=35, b=35))
            st.plotly_chart(region_fig, width="stretch")

    with region_col_2:
        st.subheader("Revenue by Segment")
        if top_segment.empty:
            st.info("Kolom segment tidak tersedia atau tidak dipilih.")
        else:
            segment_fig = px.bar(
                top_segment,
                x="name",
                y="revenue",
                text="revenue",
                labels={"name": "Segment", "revenue": "Revenue"},
                color_discrete_sequence=[SECONDARY],
            )
            segment_fig.update_traces(texttemplate="%{y:.3s}", textposition="outside")
            st.plotly_chart(base_fig(segment_fig), width="stretch")

    st.subheader("Revenue by State atau City")
    geo_choice = top_state if not top_state.empty else top_city
    geo_label = "State" if not top_state.empty else "City"
    if geo_choice.empty:
        st.info("Kolom state/city tidak tersedia atau tidak dipilih.")
    else:
        st.plotly_chart(bar_chart(geo_choice.head(15), "revenue", "name", f"Top {geo_label} by Revenue", ACCENT), width="stretch")

    st.subheader("Tabel Ringkasan Region/Segment")
    summary_parts = []
    if not region_summary.empty:
        summary_parts.append(region_summary.assign(dimension="Region"))
    if not segment_summary.empty:
        summary_parts.append(segment_summary.assign(dimension="Segment"))

    if summary_parts:
        combined_summary = pd.concat(summary_parts, ignore_index=True)[["dimension", "name", "total_revenue", "total_orders"]]
        st.dataframe(format_revenue_table(combined_summary, ["total_revenue"]), width="stretch", hide_index=True)
    else:
        st.info("Ringkasan region/segment belum tersedia.")

with tab_forecast:
    st.subheader("Actual Revenue vs Forecast Revenue")
    st.markdown(f"<p class='section-note'>Model: {forecast_result.method}. {forecast_result.message}</p>", unsafe_allow_html=True)

    if forecast_df.empty:
        st.warning("Forecasting belum bisa dibuat karena data revenue bulanan kosong.")
    else:
        forecast_fig = px.line(
            forecast_result.chart_data,
            x="month",
            y="value",
            color="series",
            line_dash="series",
            markers=True,
            labels={"month": "Bulan", "value": "Revenue", "series": ""},
            color_discrete_map={"Actual Revenue": ACCENT, "Forecast Revenue": DANGER},
        )
        forecast_fig.update_traces(hovertemplate="%{x|%b %Y}<br>Revenue: %{y:,.2f}<extra></extra>")
        st.plotly_chart(base_fig(forecast_fig), width="stretch")

        forecast_next = float(forecast_df["forecast_revenue"].iloc[0])
        avg_forecast = float(forecast_df["forecast_revenue"].mean())
        forecast_growth = (
            ((float(forecast_df["forecast_revenue"].iloc[-1]) - forecast_next) / forecast_next) * 100
            if forecast_next
            else 0
        )

        f_cols = st.columns(3)
        f_cols[0].metric("Forecast Next Period", format_compact_number(forecast_next))
        f_cols[1].metric("Average Forecast", format_compact_number(avg_forecast))
        f_cols[2].metric("Forecast Growth", format_percentage(forecast_growth))

        st.info(forecast_interpretation)

        st.subheader("Forecast Table")
        forecast_display = forecast_df.copy()
        forecast_display["month"] = forecast_display["month"].dt.strftime("%b %Y")
        forecast_display["forecast_revenue"] = forecast_display["forecast_revenue"].map(format_decimal)
        st.dataframe(forecast_display, width="stretch", hide_index=True)

        st.download_button(
            "Download forecast result CSV",
            data=to_csv_download(forecast_df),
            file_name="forecast_result.csv",
            mime="text/csv",
        )

    st.subheader("Model Evaluation")
    if forecast_result.metrics:
        e_cols = st.columns(3)
        e_cols[0].metric("MAE", format_decimal(forecast_result.metrics["mae"]))
        e_cols[1].metric("RMSE", format_decimal(forecast_result.metrics["rmse"]))
        e_cols[2].metric("MAPE", format_percentage(forecast_result.metrics["mape"]))
    else:
        st.info("Evaluation metrics belum tersedia karena jumlah data bulanan belum cukup untuk train/test split yang stabil.")

    st.subheader("Model Comparison")
    if forecast_result.model_comparison.empty:
        st.info("Model comparison belum tersedia karena jumlah data bulanan belum cukup.")
    else:
        comparison_display = forecast_result.model_comparison.copy()
        comparison_display["mae"] = comparison_display["mae"].map(format_decimal)
        comparison_display["rmse"] = comparison_display["rmse"].map(format_decimal)
        comparison_display["mape"] = comparison_display["mape"].map(format_percentage)
        st.dataframe(comparison_display, width="stretch", hide_index=True)
        st.caption(f"Model terbaik berdasarkan MAPE terendah: {forecast_result.method}")

with tab_recommendation:
    st.subheader("Insight Otomatis")
    if insights:
        insight_df = pd.DataFrame([{"insight": key, "value": value} for key, value in insights.items()])
        st.dataframe(insight_df, width="stretch", hide_index=True)
    else:
        st.info("Insight belum tersedia.")

    st.subheader("Rekomendasi Bisnis")
    if recommendations:
        for recommendation in recommendations:
            st.markdown(f"- {recommendation}")
    else:
        st.info("Rekomendasi belum tersedia.")

    st.subheader("Forecast Interpretation")
    st.info(forecast_interpretation)

    st.subheader("Monthly Revenue Anomalies")
    if monthly_anomalies.empty:
        st.info("Tidak ada anomaly ekstrem pada revenue bulanan berdasarkan filter saat ini.")
    else:
        for row in monthly_anomalies.itertuples(index=False):
            direction = "kenaikan tajam" if row.anomaly_type == "spike" else "penurunan tajam"
            st.markdown(f"- {row.month:%b %Y}: {direction} sebesar {format_percentage(row.pct_change)}.")

    st.download_button(
        "Download insight summary TXT",
        data=insight_summary_text.encode("utf-8"),
        file_name="insight_summary.txt",
        mime="text/plain",
    )

with tab_preview:
    preview_col_1, preview_col_2 = st.columns(2)
    with preview_col_1:
        st.subheader("Preview Data Mentah")
        st.dataframe(raw_df.head(100), width="stretch")

    with preview_col_2:
        st.subheader("Preview Data Setelah Cleaning")
        st.dataframe(filtered_df.head(100), width="stretch")

    st.download_button(
        "Download cleaned data CSV",
        data=to_csv_download(filtered_df),
        file_name="cleaned_sales_data.csv",
        mime="text/csv",
    )

    st.subheader("Missing Value Summary")
    st.dataframe(get_missing_value_summary(filtered_df), width="stretch", hide_index=True)

    st.subheader("Data Type Summary")
    st.dataframe(get_dtype_summary(filtered_df), width="stretch", hide_index=True)
