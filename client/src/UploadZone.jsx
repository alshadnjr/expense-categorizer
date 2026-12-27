import { useState, useRef } from 'react'
import { categorizeFile } from './lib/api'

export default function UploadZone({ onResult }) {
  const [dragOver, setDragOver] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const inputRef = useRef(null)

  async function handleFile(file) {
    if (!file || !file.name.toLowerCase().endsWith('.csv')) {
      setError('Please select a CSV file')
      return
    }
    setLoading(true)
    setError(null)

    try {
      onResult(await categorizeFile(file))
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function handleDrop(e) {
    e.preventDefault()
    setDragOver(false)
    handleFile(e.dataTransfer.files[0])
  }

  return (
    <div
      onDragOver={e => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      onKeyDown={e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inputRef.current?.click() }
      }}
      role="button"
      tabIndex={0}
      aria-label="Upload a CSV file"
      className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
        dragOver ? 'border-emerald-400 bg-emerald-950/30' : 'border-gray-700 hover:border-gray-500'
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".csv"
        className="hidden"
        onClick={e => e.stopPropagation()}
        onChange={e => { handleFile(e.target.files[0]); e.target.value = '' }}
      />

      {loading ? (
        <div className="flex flex-col items-center gap-2">
          <div className="w-8 h-8 border-2 border-emerald-400 border-t-transparent rounded-full animate-spin" />
          <p className="text-sm text-gray-400">Processing...</p>
        </div>
      ) : (
        <>
          <svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" className="mx-auto mb-3 text-gray-500"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
          <p className="text-gray-300 font-medium">Drop a CSV here or click to browse</p>
          <p className="text-xs text-gray-500 mt-1">Columns: description, amount (optional), date (optional)</p>
        </>
      )}

      {error && <p role="alert" className="text-red-400 text-sm mt-3">{error}</p>}
    </div>
  )
}
