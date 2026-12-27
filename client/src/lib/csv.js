// Parses CSV with quoted commas, doubled quotes and line breaks inside quotes.
export function parseCSV(text) {
  const records = []
  let record = []
  let field = ''
  let quoted = false

  const endField = () => { record.push(field); field = '' }
  const endRecord = () => {
    endField()
    if (record.some(value => value !== '')) records.push(record)
    record = []
  }

  for (let i = 0; i < text.length; i++) {
    const char = text[i]
    if (quoted) {
      if (char !== '"') field += char
      else if (text[i + 1] === '"') { field += '"'; i++ }
      else quoted = false
    } else if (char === '"') quoted = true
    else if (char === ',') endField()
    else if (char === '\n') endRecord()
    else if (char !== '\r') field += char
  }
  if (field || record.length) endRecord()

  const [headers, ...rows] = records
  if (!headers) return []
  return rows.map(row => Object.fromEntries(headers.map((h, i) => [h.trim(), (row[i] ?? '').trim()])))
}
