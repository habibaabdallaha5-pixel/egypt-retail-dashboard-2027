"""Egypt Retail Executive BI Dashboard (BIDM Section 5, Assignment 3)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

MARGIN_TARGET = 24.0
RATING_TARGET = 4.0
BASE_DIR = Path(__file__).resolve().parent
candidate_paths = [
    BASE_DIR / "data" / "egypt_retail_sales.csv",
    BASE_DIR / "data " / "egypt_retail_sales.csv",
    BASE_DIR / " data" / "egypt_retail_sales.csv",
    BASE_DIR / "egypt_retail_sales.csv",
]
DATA_PATH = next((p for p in candidate_paths if p.exists()), candidate_paths[0])

st.set_page_config(page_title="Egypt Retail BI", page_icon="📊", layout="wide")


@st.cache_data
def load_data():
    csv_files = list(BASE_DIR.rglob("*.csv"))
    if not csv_files:
        import subprocess, sys
        subprocess.run([sys.executable, str(BASE_DIR / "generate_data.py")], check=True)
        csv_files = list(BASE_DIR.rglob("*.csv"))
    return pd.read_csv(csv_files[0], parse_dates=["Date"])


def summarize(data, by):
    """Aggregate by one or more columns; margin is weighted by revenue."""
    out = data.groupby(by, as_index=False).agg(
        Revenue=("Revenue_EGP", "sum"),
        Profit=("Profit_EGP", "sum"),
        Spend=("Marketing_Spend_EGP", "sum"),
        Rating=("Customer_Rating", "mean"),
    )
    out["Margin_Pct"] = out["Profit"] / out["Revenue"] * 100
    return out


df = load_data()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
months = sorted(df["YearMonth"].unique())
start, end = st.sidebar.select_slider(
    "Month range", options=months, value=("2026-01", months[-1])
)
selected = {}
for column in ["Branch", "Category", "Channel"]:
    options = sorted(df[column].unique())
    selected[column] = st.sidebar.multiselect(column, options, default=options)

dimension_mask = pd.Series(True, index=df.index)
for column, values in selected.items():
    dimension_mask &= df[column].isin(values)
filtered = df[dimension_mask & df["YearMonth"].between(start, end)]

st.title("📊 Egypt Retail Executive Dashboard")
st.caption("Synthetic demo data (Jan 2025 – Jun 2026). Not real company results.")

if filtered.empty:
    st.warning("No data matches these filters. Select at least one value in each filter.")
    st.stop()

# ---------- Same months one year earlier (for YoY) ----------
current_months = pd.PeriodIndex(filtered["YearMonth"].unique(), freq="M")
prior_months = [str(m - 12) for m in current_months]
prior = df[dimension_mask & df["YearMonth"].isin(prior_months)]
# Compare only when every selected month has a prior-year match
has_prior = set(prior_months) <= set(prior["YearMonth"])

revenue = filtered["Revenue_EGP"].sum()
profit = filtered["Profit_EGP"].sum()
margin = profit / revenue * 100
roas = revenue / filtered["Marketing_Spend_EGP"].sum()
rating = filtered["Customer_Rating"].mean()


def yoy(current, column):
    if not has_prior:
        return None
    return f"{(current / prior[column].sum() - 1) * 100:+.1f}% YoY"


# ---------- KPI cards ----------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"EGP {revenue / 1e6:.2f}M", yoy(revenue, "Revenue_EGP"))
k2.metric("Net Profit", f"EGP {profit / 1e6:.2f}M", yoy(profit, "Profit_EGP"))
k3.metric("Profit Margin", f"{margin:.1f}%", f"{margin - MARGIN_TARGET:+.1f} pts vs target")
k4.metric("Marketing ROAS", f"{roas:.1f}x")
k5.metric("Avg Rating", f"{rating:.2f} / 5", f"{rating - RATING_TARGET:+.2f} vs target")
if not has_prior:
    st.caption("YoY is hidden because the selected period has no full prior-year match.")

# ---------- Automated insights (checked per branch, category and quarter) ----------
segments = summarize(filtered, ["Branch", "Category", "Quarter"])
low = segments[segments["Rating"] < RATING_TARGET].sort_values("Rating")
if not low.empty:
    worst = low.iloc[0]
    st.warning(
        f"⚠️ Action needed: {worst['Branch']} / {worst['Category']} in {worst['Quarter']} "
        f"has a {worst['Rating']:.2f} rating and {worst['Margin_Pct']:.1f}% margin. "
        "Investigate the cause."
    )
else:
    st.success(f"✅ Every branch/category/quarter meets the {RATING_TARGET:.1f} rating target.")

if margin < MARGIN_TARGET:
    st.warning(f"Overall margin is below the {MARGIN_TARGET:.0f}% target.")

branches = summarize(filtered, "Branch").sort_values("Revenue", ascending=False)
leader = branches.iloc[0]
st.info(
    f"🏆 {leader['Branch']} leads the selection with EGP {leader['Revenue'] / 1e6:.2f}M "
    f"({leader['Revenue'] / revenue * 100:.1f}% of revenue)."
)

overview, relationship, drill = st.tabs(["Overview", "Marketing & Drill-down", "Data Explorer"])

with overview:
    # Visual 1: trend
    monthly = summarize(filtered, "YearMonth")
    trend = make_subplots(specs=[[{"secondary_y": True}]])
    trend.add_trace(
        go.Bar(x=monthly["YearMonth"], y=monthly["Revenue"], name="Revenue (EGP)"),
        secondary_y=False,
    )
    trend.add_trace(
        go.Scatter(x=monthly["YearMonth"], y=monthly["Margin_Pct"], name="Margin %",
                   mode="lines+markers", line=dict(width=3, color="#10B981")),
        secondary_y=True,
    )
    trend.update_layout(title="Monthly Revenue and Profit Margin", hovermode="x unified")
    trend.update_xaxes(type="category")
    trend.update_yaxes(title_text="Revenue (EGP)", rangemode="tozero", secondary_y=False)
    trend.update_yaxes(title_text="Margin %", secondary_y=True)
    st.plotly_chart(trend)

    # Visual 2: comparison
    categories = summarize(filtered, "Category").sort_values("Revenue")
    bar = px.bar(categories, x="Revenue", y="Category", orientation="h", color="Margin_Pct",
                 color_continuous_scale="Tealgrn", text_auto=".3s",
                 title="Revenue by Category (color = margin %)")
    st.plotly_chart(bar)

    # Branch scorecard with sparklines
    st.subheader("Branch Scorecard")
    spark = (filtered.groupby(["Branch", "YearMonth"])["Revenue_EGP"].sum()
             .groupby(level="Branch").apply(list))
    scorecard = branches.assign(
        Revenue_M=branches["Revenue"] / 1e6,
        Trend=branches["Branch"].map(spark),
    )[["Branch", "Revenue_M", "Margin_Pct", "Rating", "Trend"]]
    st.dataframe(
        scorecard,
        hide_index=True,
        column_config={
            "Revenue_M": st.column_config.ProgressColumn(
                "Revenue", format="EGP %.1fM", min_value=0.0,
                max_value=float(scorecard["Revenue_M"].max())),
            "Margin_Pct": st.column_config.NumberColumn("Margin", format="%.1f%%"),
            "Rating": st.column_config.NumberColumn("CSAT", format="⭐ %.2f"),
            "Trend": st.column_config.LineChartColumn("Monthly Revenue Trend"),
        },
    )

with relationship:
    # Visual 3: relationship
    points = summarize(filtered, ["Branch", "Category", "YearMonth"])
    scatter = px.scatter(points, x="Spend", y="Revenue", size="Profit", color="Category",
                         hover_name="Branch", hover_data=["YearMonth"],
                         trendline="ols", trendline_scope="overall",
                         title="Marketing Spend vs Revenue (bubble = profit)")
    st.plotly_chart(scatter)
    st.caption("Correlation does not prove that marketing spend causes the revenue.")

    # Visual 4: drill-down
    tree = summarize(filtered, ["Branch", "Category", "Channel"])
    sunburst = px.sunburst(tree, path=["Branch", "Category", "Channel"], values="Revenue",
                           title="Click to drill down: Branch → Category → Channel")
    st.plotly_chart(sunburst)

with drill:
    st.subheader(f"Filtered records ({len(filtered):,} rows)")
    st.dataframe(filtered, hide_index=True)
    st.download_button("⬇️ Download filtered CSV",
                       filtered.to_csv(index=False).encode("utf-8-sig"),
                       file_name="filtered_sales.csv", mime="text/csv")
