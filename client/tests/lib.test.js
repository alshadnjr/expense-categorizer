import test from 'node:test'
import assert from 'node:assert/strict'
import { parseCSV } from '../src/lib/csv.js'
import { summarize } from '../src/lib/summary.js'

test('parses quoted commas, quotes and line breaks', () => {
  const rows = parseCSV('description,amount\r\n"SHOP, THE ""BEST""\nONE","1,200.50"\r\nUBER,5\r\n')
  assert.deepEqual(rows, [
    { description: 'SHOP, THE "BEST"\nONE', amount: '1,200.50' },
    { description: 'UBER', amount: '5' },
  ])
})

test('handles empty input, blank lines and short rows', () => {
  assert.deepEqual(parseCSV(''), [])
  assert.deepEqual(parseCSV('a,b\n'), [])
  assert.deepEqual(parseCSV('a,b\n1\n\n'), [{ a: '1', b: '' }])
})

test('monthly spending leaves out income, like the total does', () => {
  const s = summarize([
    { category: 'Food', amount: '$10.00', date: '2026-07-01' },
    { category: 'Income', amount: '5,200.00', date: '2026-07-01' },
    { category: 'Rent', amount: '1,800', date: '2026-08-01' },
    { category: 'Food', amount: 'n/a', date: '2026-08-01' },
  ])
  assert.equal(s.total, 1810)
  assert.deepEqual(s.byCategory, { Food: 10, Rent: 1800 })
  assert.deepEqual(s.byMonth, { '2026-07': 10, '2026-08': 1800 })
})
