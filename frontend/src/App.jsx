// Main dashboard that fetches data and renders feature panels.
import { useEffect, useMemo, useState } from "react";

// Dashboard container for the Smart Financial Coach UI.
import InsightCard from "./components/InsightCard.jsx";
import GoalForecastForm from "./components/GoalForecastForm.jsx";
import SubscriptionList from "./components/SubscriptionList.jsx";
import StabilityCard from "./components/StabilityCard.jsx";
import TransactionsTable from "./components/TransactionsTable.jsx";

const API_BASE = "http://localhost:8000/api";

// Main application shell for the Smart Financial Coach demo.
export default function App() {
  const [transactions, setTransactions] = useState([]);
  const [insights, setInsights] = useState([]);
  const [clusters, setClusters] = useState([]);
  const [clusterFeatures, setClusterFeatures] = useState([]);
  const [subscriptions, setSubscriptions] = useState([]);
  const [grayCharges, setGrayCharges] = useState([]);
  const [incomeStability, setIncomeStability] = useState(null);
  const [goalForecast, setGoalForecast] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    // Fetch all data needed for the dashboard.
    const fetchAll = async () => {
      try {
        const [txnRes, insightRes, subRes, stabilityRes] = await Promise.all([
          fetch(`${API_BASE}/transactions`),
          fetch(`${API_BASE}/spending-insights`),
          fetch(`${API_BASE}/subscriptions`),
          fetch(`${API_BASE}/income-stability`)
        ]);

        const txnData = await txnRes.json();
        const insightData = await insightRes.json();
        const subData = await subRes.json();
        const stabilityData = await stabilityRes.json();

        setTransactions(txnData.transactions || []);
        setInsights(insightData.insights || []);
        setClusters(insightData.clusters || []);
        setClusterFeatures(insightData.kmeans_features || []);
        setSubscriptions(subData.subscriptions || []);
        setGrayCharges(subData.gray_charges || []);
        setIncomeStability(stabilityData);
      } catch (fetchError) {
        setError("Unable to load demo data. Check that the API is running.");
      } finally {
        setLoading(false);
      }
    };

    fetchAll();
  }, []);

  const metrics = useMemo(() => {
    const totalSpend = transactions
      .filter((txn) => txn.amount < 0)
      .reduce((sum, txn) => sum + Math.abs(txn.amount), 0);
    const totalIncome = transactions
      .filter((txn) => txn.amount > 0)
      .reduce((sum, txn) => sum + txn.amount, 0);

    return {
      totalSpend,
      totalIncome,
      activeSubscriptions: subscriptions.length,
      grayCharges: grayCharges.length
    };
  }, [transactions, subscriptions, grayCharges]);

  const clusterSpend = useMemo(() => {
    if (!clusterFeatures.length) {
      return [];
    }
    const grouped = clusterFeatures.reduce((acc, item) => {
      const key = item.cluster;
      if (!acc[key]) {
        acc[key] = { cluster: key, total: 0, categories: [] };
      }
      acc[key].total += item.total_spend;
      acc[key].categories.push(item.category);
      return acc;
    }, {});
    return Object.values(grouped).sort((a, b) => b.total - a.total);
  }, [clusterFeatures]);

  const clusterPieStyle = useMemo(() => {
    if (!clusterSpend.length) {
      return { background: "#f0f0f0" };
    }
    const total = clusterSpend.reduce((sum, item) => sum + item.total, 0);
    let current = 0;
    const colors = ["#ff6b35", "#7dd8b3", "#f4c95d"];
    const slices = clusterSpend.map((item, index) => {
      const start = (current / total) * 100;
      current += item.total;
      const end = (current / total) * 100;
      return `${colors[index % colors.length]} ${start}% ${end}%`;
    });
    return { background: `conic-gradient(${slices.join(", ")})` };
  }, [clusterSpend]);

  const handleGoalForecast = async (payload) => {
    // Submit goal details to the API for forecasting.
    const response = await fetch(`${API_BASE}/goal-forecast`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    setGoalForecast(data);
  };

  if (loading) {
    return <div className="loading">Loading your coach dashboard...</div>;
  }

  if (error) {
    return <div className="error-banner">{error}</div>;
  }

  return (
    <div className="app">
      <header className="hero">
        <div>
          <p className="eyebrow">Smart Financial Coach</p>
          <h1>Turn raw transactions into confident money moves.</h1>
          <p className="subhead">
            AI-driven insights, forecasts, and subscription cleanup to help you build
            better habits without the overwhelm.
          </p>
        </div>
        <div className="hero-card">
          <h3>Smart Features</h3>
          <ul className="hero-list">
            <li>Highlights your biggest spending patterns and shifts.</li>
            <li>Forecasts if you are on track for your savings goal.</li>
            <li>Finds subscriptions and gray charges in one list.</li>
            <li>Flags income stability and recommends a buffer.</li>
          </ul>
        </div>
      </header>

      <section className="metrics">
        <div className="metric-card">
          <span>Total Income</span>
          <strong>${metrics.totalIncome.toFixed(0)}</strong>
        </div>
        <div className="metric-card">
          <span>Total Spend</span>
          <strong>${metrics.totalSpend.toFixed(0)}</strong>
        </div>
        <div className="metric-card">
          <span>Active Subscriptions</span>
          <strong>{metrics.activeSubscriptions}</strong>
        </div>
        <div className="metric-card">
          <span>Gray Charges</span>
          <strong>{metrics.grayCharges}</strong>
        </div>
      </section>

      <section className="grid">
        <div className="panel">
          <h2>Intelligent Spending Insights</h2>
          <p className="panel-subtitle">
            See where your money goes most and get friendly nudges when spending jumps.
          </p>
          <div className="insight-grid">
            {insights.map((insight, index) => (
              <InsightCard key={`${insight.category}-${index}`} insight={insight} />
            ))}
          </div>
          <div className="cluster-list">
            {clusters.map((cluster) => (
              <div key={`cluster-${cluster.cluster}`} className="cluster-pill">
                Cluster {cluster.cluster + 1}: {cluster.top_categories.join(", ")}
              </div>
            ))}
          </div>
          <div className="cluster-chart">
            <div className="cluster-pie" style={clusterPieStyle} />
            <div className="cluster-legend">
              {clusterSpend.map((item, index) => (
                <div key={`cluster-legend-${item.cluster}`} className="legend-row">
                  <span className={`legend-swatch swatch-${index}`} />
                  <span>
                    Cluster {item.cluster + 1}: ${item.total.toFixed(0)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="panel">
          <h2>Personalized Goal Forecasting</h2>
          <p className="panel-subtitle">
            Check if your savings goal is realistic and get simple, non-judgmental tips.
          </p>
          <div className="panel-spacer" />
          <GoalForecastForm onSubmit={handleGoalForecast} forecast={goalForecast} />
        </div>
      </section>

      <section className="grid">
        <div className="panel">
          <h2>Subscription & Gray Charge Detector</h2>
          <p className="panel-subtitle">
            Find recurring bills and small charges you may have forgotten about.
          </p>
          <SubscriptionList subscriptions={subscriptions} grayCharges={grayCharges} />
        </div>

        <div className="panel">
          <h2>Income Stability Coach</h2>
          <p className="panel-subtitle">
            Understand if your income is steady and how much buffer you should keep.
          </p>
          <StabilityCard data={incomeStability} />
        </div>
      </section>

      <section className="panel">
        <h2>Financial Visibility</h2>
        <p className="panel-subtitle">
          A clean transaction ledger shows exactly where money is going.
        </p>
        <TransactionsTable transactions={transactions} />
      </section>

      <footer className="footer">
        <p>Copyright © Mitali Admuthe</p>
      </footer>
    </div>
  );
}
