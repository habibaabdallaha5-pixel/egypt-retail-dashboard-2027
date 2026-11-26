"""Create the SYNTHETIC Egypt retail dataset (not real company data).

Some patterns are planted on purpose (e.g. a Giza Electronics problem in Q1 2026),
so the dashboard has something to detect.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

BRANCHES = {"Cairo": 1.30, "Alexandria": 1.00, "Giza": 0.90, "New Capital": 0.75, "Mansoura": 0.60}
# category: (average monthly revenue per channel, base profit margin)
CATEGORIES = {
    "Electronics": (95_000, 0.19),
    "Home Appliances": (76_000, 0.23),
    "Groceries": (64_000, 0.13),
    "Fashion": (49_000, 0.36),
    "Beauty & Care": (41_000, 0.42),
}
CHANNELS = {"Online": 0.90, "In-Store": 1.10}

rows = []
for date in pd.date_range("2025-01-01", "2026-06-01", freq="MS"):
    for branch, scale in BRANCHES.items():
        for category, (base, base_margin) in CATEGORIES.items():
            for channel, share in CHANNELS.items():
                growth = 1.12 if date.year == 2026 else 1.0
                if channel == "Online" and date.year == 2026:
                    growth *= 1.10
                season = 0.85 if date.month == 3 else 1.0
                if branch == "Alexandria" and date.month == 6:
                    season *= 1.22
                revenue = base * scale * share * growth * season * rng.normal(1, 0.08)
                margin = base_margin + rng.normal(0, 0.012)
                rating = rng.normal(4.4, 0.12)
                if branch == "Giza" and category == "Electronics" and date.year == 2026 and date.month <= 3:
                    margin -= 0.05
                    rating -= 0.75
                spend = revenue * rng.uniform(0.08, 0.14)
                profit = revenue * margin
                rows.append({
                    "Date": date.date(), "Year": date.year,
                    "Quarter": f"{date.year}-Q{date.quarter}", "YearMonth": date.strftime("%Y-%m"),
                    "Branch": branch, "Category": category, "Channel": channel,
                    "Revenue_EGP": round(revenue, 2), "Cost_EGP": round(revenue - profit, 2),
                    "Profit_EGP": round(profit, 2), "Profit_Margin_Pct": round(margin * 100, 2),
                    "Marketing_Spend_EGP": round(spend, 2),
                    "Customer_Rating": round(float(np.clip(rating, 1, 5)), 2),
                })

out = Path(__file__).parent / "data" / "egypt_retail_sales.csv"
out.parent.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Wrote {len(rows)} rows to {out.name}")
