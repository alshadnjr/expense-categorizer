export function parseAmount(value) {
  return parseFloat(String(value ?? '').replace(/[$,]/g, ''))
}

// Income is left out everywhere so the total and both charts agree.
export function summarize(transactions) {
  const summary = { total: 0, byCategory: {}, byMonth: {} }
  for (const { category, amount, date } of transactions) {
    const value = parseAmount(amount)
    if (Number.isNaN(value) || category === 'Income') continue
    summary.total += value
    summary.byCategory[category] = (summary.byCategory[category] || 0) + value
    if (date) {
      const month = date.slice(0, 7)
      summary.byMonth[month] = (summary.byMonth[month] || 0) + value
    }
  }
  return summary
}
