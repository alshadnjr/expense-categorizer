import { useState, useCallback } from 'react'
import UploadZone from './UploadZone'
import ResultsTable from './ResultsTable'
import Dashboard from './Dashboard'
import ManualEntry from './ManualEntry'


const CATEGORIES = [
  'Food', 'Rent', 'Transport', 'Subscriptions', 'Shopping',
  'Utilities', 'Entertainment', 'Health', 'Income', 'Other',
]

export default function App() {
  const [transactions, setTransactions] = useState([])
  const [activeTab, setActiveTab] = useState('upload')
  const [corrections, setCorrections] = useState({})

  const handleCsvResult = useCallback((rows) => {
    setTransactions(rows)
    setCorrections({})
  }, [])

  const handleCorrection = useCallback((index, newCategory) => {
    setCorrections(prev => ({ ...prev, [index]: newCategory }))
  }, [])

  const handleSaveCorrections = useCallback(() => {
    console.log('Corrections saved:', corrections)
    const updated = transactions.map((t, i) => ({
      ...t,
      predicted_category: corrections[i] || t.predicted_category,
    }))
    console.log('Updated transactions:', updated)
  }, [corrections, transactions])

  const handleManualAdd = useCallback((result) => {
    setTransactions(prev => [result, ...prev])
  }, [])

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
          <ManualEntry onAdd={handleManualAdd} categories={CATEGORIES} />
        )}

        {transactions.length > 0 && (
          <>
            <ResultsTable
              transactions={transactions}
              corrections={corrections}
              onCorrection={handleCorrection}
              categories={CATEGORIES}
            />

            {Object.keys(corrections).length > 0 && (
              <div className="flex justify-center">
                <button
                  onClick={handleSaveCorrections}
                  className="bg-emerald-600 hover:bg-emerald-500 text-white px-6 py-2 rounded-lg text-sm font-medium transition-colors"
                >
                  Save Corrections ({Object.keys(corrections).length})
                </button>
              </div>
            )}

            <Dashboard transactions={transactions} corrections={corrections} />
          </>
        )}

        {transactions.length === 0 && activeTab === 'upload' && (
          <div className="text-center py-16 text-gray-500">
            <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className="mx-auto mb-4 opacity-50"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
            <p className="text-lg">Upload a CSV to get started</p>
            <p className="text-sm mt-1">CSV should have a <code className="text-emerald-400">description</code> column</p>
          </div>
        )}
      </main>
    </div>
  )
}
