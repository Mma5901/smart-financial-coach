# FastAPI app wiring for Smart Financial Coach endpoints and CORS.
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from services.data_loader import load_transactions
from services.insights import build_spending_insights
from services.forecasting import build_goal_forecast
from services.subscriptions import find_subscriptions
from services.stability import income_stability_insight

app = FastAPI(title="Smart Financial Coach API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"]
    ,  # Simple demo setup; lock down in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GoalRequest(BaseModel):
    goal_amount: float = Field(..., gt=0)
    months: int = Field(..., ge=1, le=60)


@app.get("/api/transactions")
def get_transactions():
    """Return demo transactions so the UI can render a dashboard."""
    transactions = load_transactions()
    # Convert dates to strings for clean JSON serialization.
    transactions["date"] = transactions["date"].dt.strftime("%Y-%m-%d")
    return {"transactions": transactions.to_dict(orient="records")}


@app.get("/api/spending-insights")
def spending_insights():
    """Return AI-driven spending insights using clustering + trend analysis."""
    transactions = load_transactions()
    return build_spending_insights(transactions)


@app.post("/api/goal-forecast")
def goal_forecast(request: GoalRequest):
    """Return probabilistic forecast and suggestions for the savings goal."""
    transactions = load_transactions()
    return build_goal_forecast(transactions, request.goal_amount, request.months)


@app.get("/api/subscriptions")
def subscriptions():
    """Return recurring subscriptions and gray charges."""
    transactions = load_transactions()
    return find_subscriptions(transactions)


@app.get("/api/income-stability")
def income_stability():
    """Return income stability classification and emergency buffer guidance."""
    transactions = load_transactions()
    return income_stability_insight(transactions)


@app.get("/api/health")
def health():
    """Simple health check endpoint."""
    return {"status": "ok"}
