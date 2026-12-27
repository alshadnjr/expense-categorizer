import { useState } from 'react'
import UploadZone from './UploadZone'
import ResultsTable from './ResultsTable'
import Dashboard from './Dashboard'
import ManualEntry from './ManualEntry'
import LearnedMerchants from './LearnedMerchants'
import { categorizeMany, saveCorrections } from './lib/api'


const CATEGORIES = [
  'Food', 'Rent', 'Transport', 'Subscriptions', 'Shopping',
  'Utilities', 'Entertainment', 'Health', 'Income', 'Other',
]

let nextId = 1
const withId = transaction => ({ ...transaction, id: nextId++ })

export default function App() {
  const [transactions, setTransactions] = useState([])
  const [activeTab, setActiveTab] = useState('upload')
  const [edits, setEdits] = useState({})
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState(null)
  const [learnedVersion, setLearnedVersion] = useState(0)

  const editCount = Object.keys(edits).length

  function handleCsvResult(rows) {
    setTransactions(rows.map(withId))
    setEdits({})
    setMessage(null)
  }

  function handleEdit(id, category) {
    setEdits(prev => ({ ...prev, [id]: category }))
    setMessage(null)
  }

  async function handleSave() {
    setSaving(true)
    setMessage(null)
    let saved = 0
    try {
      // Rows without a description have no merchant to learn from
      const teachable = transactions.filter(t => edits[t.id] && t.description?.trim())
      let refreshed = null
      if (teachable.length > 0) {
        ({ saved } = await saveCorrections(
          teachable.map(t => ({ description: t.description, category: edits[t.id] }))
        ))
        setLearnedVersion(v => v + 1)
        refreshed = await categorizeMany(transactions.map(t => t.description || ''))
      }

      let alsoUpdated = 0
      setTransactions(transactions.map((t, i) => {
        const fresh = refreshed?.[i]
        if (fresh?.source === 'learned') {
          if (!edits[t.id] && t.source !== 'learned') alsoUpdated++
          return { ...t, ...fresh }
        }
        if (edits[t.id]) return { ...t, category: edits[t.id], source: 'manual', needsReview: false }
        return t
      }))
      setEdits({})
      setMessage({
        text: `Saved. ${plural(saved, 'merchant')} learned` +
          (alsoUpdated ? `, ${plural(alsoUpdated, 'more transaction')} updated.` : '.'),
      })
    } catch (e) {
      setMessage({ error: true, text: `${saved ? 'Learned, but the table was not refreshed' : 'Not saved'}: ${e.message}` })
    } finally {
      setSaving(false)
    }
  }

  const current = transactions.map(t => ({ ...t, category: edits[t.id] || t.category }))

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <header className="border-b border-gray-800 bg-gray-900/50 backdrop-blur sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <h1 className="text-xl font-bold tracking-tight">
            <span className="text-emerald-400">$</span> Expense Categorizer
          </h1>
          <span className="text-xs text-gray-500 bg-gray-800 px-2 py-1 rounded">MVP</span>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6 space-y-6">
        <div className="flex gap-1 bg-gray-900 rounded-lg p-1 w-fit">
          <button
            onClick={() => setActiveTab('upload')}
            className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeTab === 'upload' ? 'bg-emerald-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg> Upload CSV
          </button>
          <button
            onClick={() => setActiveTab('manual')}
            className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeTab === 'manual' ? 'bg-emerald-600 text-white' : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17 3a2.85 2.85 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg> Manual Entry
          </button>
        </div>

        {activeTab === 'upload' && (
          <UploadZone onResult={handleCsvResult} />
        )}

        {activeTab === 'manual' && (
          <ManualEntry onAdd={t => setTransactions(prev => [withId(t), ...prev])} />
        )}

        {transactions.length > 0 && (
          <>
            <ResultsTable
              transactions={transactions}
              edits={edits}
              onEdit={handleEdit}
              categories={CATEGORIES}
            />

            {(editCount > 0 || message) && (
              <div className="flex flex-wrap items-center justify-center gap-4">
                {message && (
                  <p role={message.error ? 'alert' : 'status'} className={`text-sm ${message.error ? 'text-red-400' : 'text-emerald-400'}`}>
                    {message.text}
                  </p>
                )}
                {editCount > 0 && (
                  <button
                    onClick={handleSave}
                    disabled={saving}
                    className="bg-emerald-700 hover:bg-emerald-600 disabled:opacity-50 text-white px-6 py-2 rounded-lg text-sm font-medium transition-colors"
                  >
                    {saving ? 'Saving...' : `Save and learn (${editCount})`}
                  </button>
                )}
              </div>
            )}

            <Dashboard transactions={current} />
          </>
        )}

        {transactions.length === 0 && activeTab === 'upload' && (
          <div className="text-center py-16 text-gray-500">
            <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className="mx-auto mb-4 opacity-50"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
            <p className="text-lg">Upload a CSV to get started</p>
            <p className="text-sm mt-1">CSV should have a <code className="text-emerald-400">description</code> column</p>
          </div>
        )}

        <LearnedMerchants version={learnedVersion} />
      </main>
    </div>
  )
}

function plural(count, noun) {
  return `${count} ${noun}${count === 1 ? '' : 's'}`
}
