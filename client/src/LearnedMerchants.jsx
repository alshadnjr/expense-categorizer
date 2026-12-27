import { useEffect, useState } from 'react'
import { listCorrections, removeCorrection } from './lib/api'

// Pass a new `version` after saving to reload the list.
export default function LearnedMerchants({ version }) {
  const [merchants, setMerchants] = useState([])
  const [error, setError] = useState(null)

  useEffect(() => {
    let stale = false
    listCorrections()
      .then(list => { if (!stale) { setMerchants(list); setError(null) } })
      .catch(e => { if (!stale) setError(e.message) })
    return () => { stale = true }
  }, [version])

  async function remove(id) {
    try {
      await removeCorrection(id)
      setMerchants(list => list.filter(m => m.id !== id))
      setError(null)
    } catch (e) {
      setError(e.message)
    }
  }

  if (merchants.length === 0 && !error) return null

  return (
    <details className="bg-gray-900 rounded-xl border border-gray-800">
      <summary className="px-4 py-3 text-sm font-semibold text-gray-300 cursor-pointer">
        Learned merchants ({merchants.length})
      </summary>
      <div className="px-4 pb-4">
        <p className="text-xs text-gray-400 mb-3">
          New transactions from these merchants get this category. Removing one affects future results only.
        </p>
        {error && <p role="alert" className="text-red-400 text-sm mb-3">{error}</p>}
        <ul className="divide-y divide-gray-800">
          {merchants.map(m => (
            <li key={m.id} className="flex items-center justify-between gap-3 py-2 text-sm">
              <span className="text-gray-200 truncate">{m.merchant}</span>
              <span className="flex items-center gap-4 shrink-0">
                <span className="text-emerald-400">{m.category}</span>
                <button
                  onClick={() => remove(m.id)}
                  aria-label={`Remove ${m.merchant}`}
                  className="text-gray-400 hover:text-red-400 py-1"
                >
                  Remove
                </button>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </details>
  )
}
