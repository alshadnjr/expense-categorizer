export default function ResultsTable({ transactions, corrections, onCorrection, categories }) {
  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-800 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider">
          Transactions ({transactions.length})
        </h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-800 text-gray-500 text-xs uppercase tracking-wider">
              <th className="text-left px-4 py-3 font-medium">Description</th>
              <th className="text-right px-4 py-3 font-medium">Amount</th>
              <th className="text-left px-4 py-3 font-medium">Date</th>
              <th className="text-left px-4 py-3 font-medium">Category</th>
              <th className="text-right px-4 py-3 font-medium">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map((t, i) => {
              const currentCategory = corrections[i] || t.predicted_category
              const conf = parseFloat(t.confidence || 0)
              const isCorrected = corrections[i] !== undefined
              return (
                <tr key={i} className="border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors">
                  <td className="px-4 py-3 text-gray-200 max-w-[250px] truncate">{t.description}</td>
                  <td className="px-4 py-3 text-right text-gray-300">
                    {t.amount ? formatAmount(t.amount) : '-'}
                  </td>
                  <td className="px-4 py-3 text-gray-400">{t.date || '-'}</td>
                  <td className="px-4 py-3">
                    <select
                      value={currentCategory}
                      onChange={e => onCorrection(i, e.target.value)}
                      className={`text-xs px-2 py-1.5 rounded border rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500/50 ${
                        isCorrected
                          ? 'bg-amber-950/50 border-amber-700 text-amber-300'
                          : 'bg-gray-800 border-gray-700 text-gray-200'
                      }`}
                    >
                      {categories.map(c => (
                        <option key={c} value={c}>{c}</option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <ConfidenceBadge value={conf} />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function formatAmount(val) {
  const n = parseFloat(val.replace(/[$,]/g, ''))
  if (isNaN(n)) return val
  return '$' + n.toFixed(2)
}

function ConfidenceBadge({ value }) {
  const pct = Math.round(value * 100)
  let color = 'bg-red-900/50 text-red-400'
  if (pct >= 80) color = 'bg-emerald-900/50 text-emerald-400'
  else if (pct >= 60) color = 'bg-amber-900/50 text-amber-400'
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${color}`}>
      {pct}%
    </span>
  )
}
