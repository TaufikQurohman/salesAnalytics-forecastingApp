from __future__ import annotations

import pandas as pd


def generate_recommendations(
    kpis: dict[str, float | int],
    monthly_revenue: pd.DataFrame,
    top_product: pd.DataFrame | None = None,
    top_category: pd.DataFrame | None = None,
    top_region: pd.DataFrame | None = None,
) -> list[str]:
    """Generate simple business recommendations from sales analytics."""
    recommendations: list[str] = []

    if kpis.get("total_orders", 0) == 0:
        return ["Data belum cukup untuk menghasilkan rekomendasi bisnis."]

    if len(monthly_revenue) >= 2:
        latest_revenue = monthly_revenue["revenue"].iloc[-1]
        previous_revenue = monthly_revenue["revenue"].iloc[-2]
        growth = ((latest_revenue - previous_revenue) / previous_revenue) if previous_revenue else 0

        if growth < 0:
            recommendations.append(
                "Revenue bulan terakhir menurun. Periksa produk, kategori, atau region dengan kontribusi terbesar."
            )
        elif growth > 0.1:
            recommendations.append(
                "Revenue bulan terakhir tumbuh kuat. Pertahankan kanal, produk, atau region yang mendorong kenaikan."
            )
        else:
            recommendations.append(
                "Revenue relatif stabil. Uji promo ringan atau bundling untuk mendorong pertumbuhan tambahan."
            )

    average_order_value = float(kpis.get("average_order_value", 0))
    if average_order_value > 0:
        recommendations.append(
            "Gunakan average order value sebagai acuan minimum untuk strategi upsell dan cross-sell."
        )

    if top_product is not None and not top_product.empty:
        product_name = top_product["name"].iloc[0]
        recommendations.append(
            f"Prioritaskan stok dan promosi untuk produk teratas: {product_name}."
        )

    if top_category is not None and not top_category.empty:
        category_name = top_category["name"].iloc[0]
        recommendations.append(
            f"Kategori {category_name} memberi kontribusi besar. Evaluasi peluang ekspansi varian atau paket."
        )

    if top_region is not None and not top_region.empty:
        region_name = top_region["name"].iloc[0]
        recommendations.append(
            f"Region {region_name} memiliki revenue tertinggi. Gunakan sebagai benchmark untuk region lain."
        )

    return recommendations[:6]


def generate_insights(
    monthly_revenue: pd.DataFrame,
    top_product: pd.DataFrame | None = None,
    top_category: pd.DataFrame | None = None,
    top_region: pd.DataFrame | None = None,
    forecast_df: pd.DataFrame | None = None,
) -> dict[str, str]:
    """Generate concise insight labels for the recommendation tab."""
    insights: dict[str, str] = {}

    if not monthly_revenue.empty:
        best_month = monthly_revenue.loc[monthly_revenue["revenue"].idxmax()]
        lowest_month = monthly_revenue.loc[monthly_revenue["revenue"].idxmin()]
        insights["Bulan revenue tertinggi"] = f"{best_month['month']:%b %Y}"
        insights["Bulan revenue terendah"] = f"{lowest_month['month']:%b %Y}"

    if top_product is not None and not top_product.empty:
        insights["Produk revenue tertinggi"] = str(top_product["name"].iloc[0])

    if top_category is not None and not top_category.empty:
        insights["Category revenue tertinggi"] = str(top_category["name"].iloc[0])

    if top_region is not None and not top_region.empty:
        insights["Region revenue tertinggi"] = str(top_region["name"].iloc[0])

    if forecast_df is not None and len(forecast_df) >= 2:
        first_forecast = float(forecast_df["forecast_revenue"].iloc[0])
        last_forecast = float(forecast_df["forecast_revenue"].iloc[-1])
        direction = "naik" if last_forecast > first_forecast else "turun" if last_forecast < first_forecast else "stabil"
        insights["Arah forecast"] = direction

    return insights


def build_insight_summary_text(insights: dict[str, str], recommendations: list[str]) -> str:
    """Build a TXT-friendly insight and recommendation summary."""
    lines = ["Sales Analytics & Forecasting App", "", "Insights:"]
    if insights:
        lines.extend([f"- {key}: {value}" for key, value in insights.items()])
    else:
        lines.append("- Insight belum tersedia.")

    lines.extend(["", "Business Recommendations:"])
    if recommendations:
        lines.extend([f"- {recommendation}" for recommendation in recommendations])
    else:
        lines.append("- Rekomendasi belum tersedia.")

    return "\n".join(lines)
