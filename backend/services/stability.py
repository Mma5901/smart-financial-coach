# Assesses income stability with GMM and suggests an emergency buffer.
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture


def income_stability_insight(transactions: pd.DataFrame) -> dict:
    """Classify income stability and recommend an emergency buffer."""
    # Gaussian Mixture Modeling captures stable vs variable income patterns.
    income = transactions[transactions["amount"] > 0].copy()
    if income.empty:
        return {
            "status": "unknown",
            "message": "No income transactions found yet.",
        }

    income["month"] = income["date"].dt.to_period("M").dt.to_timestamp()
    monthly_income = income.groupby("month")["amount"].sum().reset_index()

    if len(monthly_income) < 3:
        return {
            "status": "limited",
            "message": "Add a few more months of income to assess stability.",
        }

    values = monthly_income["amount"].values.reshape(-1, 1)
    gmm = GaussianMixture(n_components=min(2, len(values)), random_state=42)
    gmm.fit(values)
    clusters = gmm.predict(values)

    cluster_means = {
        cluster: values[clusters == cluster].mean() for cluster in np.unique(clusters)
    }
    stable_cluster = max(cluster_means, key=cluster_means.get)
    stability_ratio = values[clusters == stable_cluster].std() / values.mean()

    status = "stable" if stability_ratio < 0.15 else "variable"
    recommended_months = 3 if status == "stable" else 6

    message = (
        f"Your income looks {status}. Consider keeping {recommended_months} months of "
        "essential expenses as an emergency buffer."
    )

    monthly_income["month"] = monthly_income["month"].dt.strftime("%Y-%m")
    return {
        "status": status,
        "recommended_months": recommended_months,
        "message": message,
        "monthly_income": monthly_income.to_dict(orient="records"),
    }
