// Renders the transaction ledger table.
export default function TransactionsTable({ transactions }) {
  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Merchant</th>
            <th>Category</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((txn, index) => (
            <tr key={`${txn.date}-${index}`}>
              <td>{new Date(txn.date).toLocaleDateString()}</td>
              <td>{txn.merchant}</td>
              <td>{txn.category}</td>
              <td className={txn.amount < 0 ? "negative" : "positive"}>
                {txn.amount < 0 ? "-" : "+"}${Math.abs(txn.amount).toFixed(2)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
