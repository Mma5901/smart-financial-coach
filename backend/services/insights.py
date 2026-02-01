# Generates spending insights using clustering and rolling trend checks.
from __future__ import annotations

import pandas as pd
from sklearn.cluster import KMeans


def _prepare_spend(transactions: pd.DataFrame) -> pd.DataFrame:
    """Filter to expenses and normalize spending amounts."""
    expenses = transactions[transactions["amount"] < 0].copy()
    expenses["spend"] = expenses["amount"].abs()
    return expenses


def _category_features(expenses: pd.DataFrame) -> pd.DataFrame:
    """Create simple features per category for clustering."""
    grouped = (
        expenses.groupby("category")["spend"]
        .agg(avg_spend="mean", std_spend="std", total_spend="sum")
        .fillna(0.0)
        .reset_index()
    )
    return grouped


def _rolling_trends(expenses: pd.DataFrame) -> list[dict]:
    """Detect recent category spikes using rolling 30-day spend."""
    # Rolling windows help surface recent behavior shifts.
    daily = (
        expenses.groupby(["date", "category"])["spend"].sum().reset_index()
    )
    insights = []
    for category, group in daily.groupby("category"):
        group = group.sort_values("date").set_index("date")
        rolling = group["spend"].rolling("30D").sum()
        if len(rolling) < 3:
            continue
        latest = rolling.iloc[-1]
        mean = rolling.mean()
        std = rolling.std()
        if std > 0 and latest > mean + 1.2 * std:
            insights.append(
                {
                    "category": category,
                    "message": (
                        f"Your last 30-day spend in {category} is ${latest:,.0f}, "
                        f"which is above your recent trend."
                    ),
                    "latest_30_day_spend": float(latest),
                }
            )
    return insights


def build_spending_insights(transactions: pd.DataFrame) -> dict:
    """Return clustering summary and friendly insights."""
    expenses = _prepare_spend(transactions)
    if expenses.empty:
        return {"insights": [], "clusters": []}

    features = _category_features(expenses)
    if len(features) > 1:
        # K-Means clusters categories by typical spend level and variability.
        k = min(3, len(features))
        model = KMeans(n_clusters=k, random_state=42, n_init="auto")
        features["cluster"] = model.fit_predict(
            features[["avg_spend", "std_spend", "total_spend"]]
        )
    else:
        features["cluster"] = 0

    cluster_summary = (
        features.groupby("cluster")
        .apply(lambda df: df.sort_values("total_spend", ascending=False)["category"].tolist())
        .reset_index(name="top_categories")
        .to_dict(orient="records")
    )

    trend_insights = _rolling_trends(expenses)

    top_category = (
        features.sort_values("total_spend", ascending=False).iloc[0]["category"]
    )
    total_spend = features["total_spend"].sum()
    top_spend = features.loc[features["category"] == top_category, "total_spend"].iloc[0]

    insights = trend_insights
    top_cluster = (
        features.groupby("cluster")["total_spend"].sum().sort_values(ascending=False).index[0]
    )
    top_cluster_total = (
        features.groupby("cluster")["total_spend"].sum().loc[top_cluster]
    )

    insights.append(
        {
            "category": top_category,
            "message": (
                f"Top category: {top_category} at ${top_spend:,.0f} "
                f"({top_spend / total_spend * 100:.0f}% of spending).\n"
                f"Top cluster: Cluster {top_cluster + 1} at ${top_cluster_total:,.0f}."
            ),
        }
    )

    return {
        "insights": insights,
        "clusters": cluster_summary,
        "kmeans_features": features.to_dict(orient="records"),
    }
