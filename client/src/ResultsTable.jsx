import { useState } from 'react'
import { parseAmount } from './lib/summary'

export default function ResultsTable({ transactions, edits, onEdit, categories }) {
  const [onlyReview, setOnlyReview] = useState(false)
  const inReview = transactions.filter(t => t.needsReview)
  const waiting = inReview.filter(t => !edits[t.id]).length
  const rows = onlyReview ? inReview : transactions

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-800 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider">
          Transactions ({transactions.length})
        </h2>
        <div className="flex gap-1" role="group" aria-label="Filter transactions">
          <FilterButton active={!onlyReview} onClick={() => setOnlyReview(false)}>All</FilterButton>
          <FilterButton active={onlyReview} onClick={() => setOnlyReview(true)}>
            Needs review ({waiting})
          </FilterButton>
        </div>
      </div>
      {rows.length === 0 ? (
        <p className="px-4 py-8 text-center text-sm text-gray-400">Nothing left to review.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-gray-400 text-xs uppercase tracking-wider">
                <th className="text-left px-4 py-3 font-medium">Description</th>
                <th className="text-right px-4 py-3 font-medium">Amount</th>
                <th className="text-left px-4 py-3 font-medium">Date</th>
                <th className="text-left px-4 py-3 font-medium">Category</th>
                <th className="text-left px-4 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(t => (
                <tr key={t.id} className="border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors">
                  <td className="px-4 py-3 text-gray-200 max-w-[250px] truncate" title={t.description}>
                    {t.description || '(no description)'}
                  </td>
                  <td className="px-4 py-3 text-right text-gray-300">{formatAmount(t.amount)}</td>
                  <td className="px-4 py-3 text-gray-400 whitespace-nowrap">{t.date || '-'}</td>
                  <td className="px-4 py-3">
                    <select
                      aria-label={`Category for ${t.description || 'transaction without description'}`}
                      value={edits[t.id] || t.category}
                      onChange={e => onEdit(t.id, e.target.value)}
                      className={`text-xs px-2 py-1.5 rounded-md border focus:outline-none focus:ring-2 focus:ring-emerald-500/50 ${
                        edits[t.id]
                          ? 'bg-amber-950/50 border-amber-700 text-amber-300'
                          : 'bg-gray-800 border-gray-700 text-gray-200'
                      }`}
                    >
                      {categories.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap">
                    <Status
                      transaction={t}
                      edited={Boolean(edits[t.id])}
                      onConfirm={() => onEdit(t.id, t.category)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function FilterButton({ active, onClick, children }) {
  return (
    <button
      aria-pressed={active}
      onClick={onClick}
      className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
        active ? 'bg-gray-700 text-gray-100' : 'text-gray-400 hover:text-gray-200'
      }`}
    >
      {children}
    </button>
  )
}

function Status({ transaction, edited, onConfirm }) {
  if (edited) return <span className="text-xs text-amber-300">Not saved yet</span>
  if (transaction.source === 'learned') return <span className="text-xs text-emerald-400">Learned</span>
  if (transaction.source === 'manual') return <span className="text-xs text-gray-400">Set by you</span>

  // Rounded down so a flagged row never shows the threshold itself
  const pct = Math.floor(transaction.confidence * 100)
  if (!transaction.needsReview) return <span className="text-xs text-gray-400">{pct}% sure</span>
  return (
    <span className="flex items-center gap-3 text-xs">
      <span className="text-amber-300">Needs review, {pct}% sure</span>
      <button
        onClick={onConfirm}
        aria-label={`Confirm ${transaction.category} for ${transaction.description || 'transaction without description'}`}
        className="text-gray-200 border border-gray-700 hover:bg-gray-800 rounded-md px-2 py-1"
      >
        Confirm
      </button>
    </span>
  )
}

function formatAmount(value) {
  if (!value) return '-'
  const n = parseAmount(value)
  return Number.isNaN(n) ? value : `$${n.toFixed(2)}`
}
