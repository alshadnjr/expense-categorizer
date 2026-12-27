import { parseCSV } from './csv'

async function request(path, options) {
  let res
  try {
    res = await fetch(path, options)
  } catch {
    throw new Error('Could not reach the server. Check that it is running and try again.')
  }
  if (res.ok) return res
  const body = await res.json().catch(() => null)
  throw new Error(typeof body?.detail === 'string' ? body.detail : `The server returned an error (${res.status}).`)
}

const postJSON = async (path, body) =>
  (await request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })).json()

const fromPrediction = p => ({
  category: p.predicted_category,
  confidence: Number(p.confidence) || 0,
  source: p.source,
  needsReview: p.needs_review === true || p.needs_review === 'true',
})

export async function categorizeOne(description) {
  const result = await postJSON('/categorize', { description })
  return { description: result.description, ...fromPrediction(result) }
}

export async function categorizeMany(descriptions) {
  return (await postJSON('/categorize', { descriptions })).map(fromPrediction)
}

export async function categorizeFile(file) {
  const body = new FormData()
  body.append('file', file)
  const res = await request('/categorize-csv', { method: 'POST', body })
  return parseCSV(await res.text()).map(row => ({
    description: row.description,
    amount: row.amount,
    date: row.date,
    ...fromPrediction(row),
  }))
}

export const saveCorrections = items => postJSON('/corrections', { items })
export const listCorrections = async () => (await request('/corrections')).json()
export const removeCorrection = id => request(`/corrections/${id}`, { method: 'DELETE' })
