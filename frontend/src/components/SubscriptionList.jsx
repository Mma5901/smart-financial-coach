// Lists detected subscriptions and gray charges.
export default function SubscriptionList({ subscriptions, grayCharges }) {
  return (
    <div className="subscription-grid">
      <div>
        <h3>Subscriptions</h3>
        {subscriptions.length === 0 && <p>No subscriptions detected yet.</p>}
        {subscriptions.map((sub) => (
          <div key={sub.merchant} className="subscription-card">
            <strong>{sub.merchant}</strong>
            <p>
              {sub.frequency} · ${sub.average_amount.toFixed(2)} · Last charge {sub.last_charge}
            </p>
          </div>
        ))}
      </div>
      <div>
        <h3>Gray Charges</h3>
        {grayCharges.length === 0 && <p>No gray charges found.</p>}
        {grayCharges.map((charge) => (
          <div key={charge.merchant} className="subscription-card muted">
            <strong>{charge.merchant}</strong>
            <p>
              Avg ${charge.average_amount.toFixed(2)} · Last charge {charge.last_charge}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
