# Design Documentation — Smart Financial Coach

## 1) Problem Summary
Many people struggle with personal finance because transaction data is hard to interpret and generic budgeting advice does not change behavior. This project turns raw transactions into personalized, actionable insights that are easy to understand.

## 2) Target Users
- Young adults and students building habits.
- Freelancers with variable income.
- Anyone seeking clarity on spending and savings.

## 3) System Overview
The app is a two‑tier prototype:
- **Backend (FastAPI)**: Loads demo transactions, runs ML logic, exposes JSON endpoints.
- **Frontend (React)**: Renders dashboards, insights, and goal forecasts.

Data flow:
1. Frontend requests JSON from FastAPI.
2. Backend reads the local CSV and runs ML features.
3. Frontend renders the results with friendly explanations.

## 4) Feature Design and ML Methods
### Intelligent Spending Insights
- **Model**: K‑Means clustering on category features (avg spend, variance, total).
- **Trend Logic**: Rolling 30‑day spend to highlight spikes.
- **Why**: Simple, explainable grouping + quick trend signals.

### Personalized Goal Forecasting
- **Model**: Exponential Smoothing (probabilistic forecast).
- **Output**: Expected savings and a light confidence band.
- **Why**: Works with limited data.

### Subscription & Gray Charge Detector
- **Similarity**: TF‑IDF character n‑grams + cosine similarity to merge merchant name variants.
- **Recurring Pattern Mining**: Weekly/monthly cadence + amount stability.
- **Gray Charges**: Small recurring charges not strong enough to label as subscription.

### Income Stability Coach
- **Model**: Gaussian Mixture Model (GMM) on monthly income totals.
- **Output**: Stable vs variable income + emergency buffer suggestion.


## 5) Future Enhancements
- Real bank data via OAuth providers.
- User accounts and secure persistence.
- Budget automation and personalized alerts.
