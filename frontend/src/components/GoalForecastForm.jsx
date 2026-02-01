// Collects goal inputs and displays forecast results.
import { useState } from "react";

// Form for collecting a savings goal and showing forecast output.
export default function GoalForecastForm({ onSubmit, forecast }) {
  const [goalAmount, setGoalAmount] = useState(3000);
  const [months, setMonths] = useState(10);

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit({ goal_amount: Number(goalAmount), months: Number(months) });
  };

  return (
    <div>
      <form className="goal-form" onSubmit={handleSubmit}>
        <label>
          Goal Amount ($)
          <input
            type="number"
            min="100"
            value={goalAmount}
            onChange={(event) => setGoalAmount(event.target.value)}
          />
        </label>
        <label>
          Months
          <input
            type="number"
            min="1"
            max="60"
            value={months}
            onChange={(event) => setMonths(event.target.value)}
          />
        </label>
        <button type="submit">Forecast</button>
      </form>

      {forecast && (
        <div className="forecast-result">
          <h3>{forecast.on_track ? "On Track" : "Needs Adjustment"}</h3>
          <p>
            Expected savings in {forecast.months} months: ${
              Math.round(forecast.expected_savings)
            }
          </p>
          {!forecast.on_track && (
            <ul>
              {forecast.suggestions.map((item) => (
                <li key={item.title}>
                  <strong>{item.title}:</strong> {item.detail}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
