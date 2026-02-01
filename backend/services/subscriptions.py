# Detects subscriptions and gray charges using similarity and recurrence rules.
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _normalize_merchants(merchants: pd.Series) -> dict:
    """Group similar merchant names using TF-IDF + cosine similarity."""
    # Character n-grams work well for matching vendor name variants.
    unique_merchants = merchants.dropna().unique().tolist()
    if len(unique_merchants) <= 1:
        return {m: m for m in unique_merchants}

    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4))
    tfidf = vectorizer.fit_transform(unique_merchants)
    similarity = cosine_similarity(tfidf)

    clusters = {}
    visited = set()
    for idx, merchant in enumerate(unique_merchants):
        if merchant in visited:
            continue
        matches = [merchant]
        visited.add(merchant)
        for jdx, score in enumerate(similarity[idx]):
            if score > 0.75 and unique_merchants[jdx] not in visited:
                matches.append(unique_merchants[jdx])
                visited.add(unique_merchants[jdx])
        canonical = matches[0]
        for match in matches:
            clusters[match] = canonical

    return clusters


def _is_recurring(dates: list[pd.Timestamp], amounts: list[float]) -> tuple[bool, str]:
    """Determine if a set of charges looks monthly or weekly."""
    # Simple pattern mining based on cadence and amount stability.
    if len(dates) < 3:
        return False, ""

    dates = sorted(dates)
    deltas = np.diff([d.toordinal() for d in dates])
    avg_delta = deltas.mean()
    amount_std = np.std(amounts)

    if 26 <= avg_delta <= 35 and amount_std <= 5.0:
        return True, "monthly"
    if 6 <= avg_delta <= 8 and amount_std <= 3.0:
        return True, "weekly"
    return False, ""


def find_subscriptions(transactions: pd.DataFrame) -> dict:
    """Return detected subscriptions and gray charges."""
    expenses = transactions[transactions["amount"] < 0].copy()
    expenses["spend"] = expenses["amount"].abs()

    merchant_map = _normalize_merchants(expenses["merchant"])
    expenses["merchant_group"] = expenses["merchant"].map(merchant_map)

    subscriptions = []
    for merchant, group in expenses.groupby("merchant_group"):
        is_recurring, frequency = _is_recurring(group["date"].tolist(), group["spend"].tolist())
        if is_recurring:
            # Convert dates to ISO strings for JSON serialization.
            last_charge_date = group["date"].max()
            group = group.copy()
            group["date"] = group["date"].dt.strftime("%Y-%m-%d")
            subscriptions.append(
                {
                    "merchant": merchant,
                    "frequency": frequency,
                    "average_amount": float(group["spend"].mean()),
                    "last_charge": str(last_charge_date.date()),
                    "transactions": group.sort_values("date").to_dict(orient="records"),
                }
            )

    # Gray charges: recurring or small charges without clear category consistency
    gray_charges = []
    for merchant, group in expenses.groupby("merchant_group"):
        if merchant in [sub["merchant"] for sub in subscriptions]:
            continue
        if len(group) >= 2 and group["spend"].mean() < 20:
            gray_charges.append(
                {
                    "merchant": merchant,
                    "average_amount": float(group["spend"].mean()),
                    "last_charge": str(group["date"].max().date()),
                }
            )

    return {
        "subscriptions": subscriptions,
        "gray_charges": gray_charges,
    }
