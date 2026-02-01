// Renders a single spending insight card.
export default function InsightCard({ insight }) {
  return (
    <div className="insight-card">
      <h4>{insight.category}</h4>
      <p>{insight.message}</p>
    </div>
  );
}
