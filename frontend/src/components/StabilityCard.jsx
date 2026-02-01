// Displays income stability status and buffer guidance.
export default function StabilityCard({ data }) {
  if (!data) {
    return <p>Loading stability insight...</p>;
  }

  return (
    <div className="stability-card">
      <h3>Status: {data.status || "unknown"}</h3>
      <p>{data.message}</p>
      {data.recommended_months && (
        <p>Suggested emergency buffer: {data.recommended_months} months.</p>
      )}
    </div>
  );
}
