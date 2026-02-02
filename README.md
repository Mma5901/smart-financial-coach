# Smart Financial Coach

Author: Mitali Admuthe

## Overview
Smart Financial Coach is a lightweight, web app that transforms transaction data into clear, personalized insights. It targets users who want better money habits but feel overwhelmed by generic budgeting tools.

Demo Video (presentation): [https://youtu.be/Vg9xNQl5sVM](https://youtu.be/Vg9xNQl5sVM)

## Features
- **Intelligent Spending Insights**: K-Means clustering + rolling trend analysis to highlight spending patterns and spikes.
- **Personalized Goal Forecasting**: Probabilistic forecasting with Exponential Smoothing to check goal progress and suggest adjustments.
- **Subscription & Gray Charge Detector**: Recurring pattern mining + merchant similarity detection to surface recurring bills and forgotten charges.
- **Income Stability Coach**: Gaussian Mixture Modeling classifies income stability and recommends an emergency buffer.


## Tech Stack
- **Backend**: Python, FastAPI, Pandas, NumPy, scikit-learn, statsmodels
- **Frontend**: React (Vite)
- **AI/ML**: K-Means, Exponential Smoothing, TF-IDF similarity, Gaussian Mixture Model

## Project Structure
```
backend/
  main.py
  services/
  data_loader.py
  insights.py
  forecasting.py
  subscriptions.py
  stability.py
  data/transactions.csv
frontend/
  src/
    App.jsx
    components/
    styles/
```

## How to Run
### 1) Backend (FastAPI)
```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2) Frontend (React)
```
cd frontend
npm install
npm run dev
```

Open the UI at `http://localhost:5173`.

## Design Notes
- **MVP-first**: Only the core flows needed for the case study are implemented.
- **Explainable AI**: Each model is chosen for interpretability over complexity.
- **Modular services**: ML logic is separated into backend services for clarity.
- **Friendly UX**: Clear CTAs, simple language, and confidence bands instead of hard yes/no.

## API Endpoints
- `GET /api/transactions` – transaction list for the dashboard
- `GET /api/spending-insights` – spending insights + clusters
- `POST /api/goal-forecast` – goal forecasting and suggestions
- `GET /api/subscriptions` – subscriptions + gray charges
- `GET /api/income-stability` – income stability insight

## Future Enhancements
- Real bank integrations with OAuth and tokenized storage
- User-specific models and personalization loops
- Budget automation with configurable rules
- Mobile-first UI and exportable reports
