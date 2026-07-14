import { useMemo } from 'react'
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js'
import { Doughnut, Bar } from 'react-chartjs-2'

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement)

const CATEGORY_COLORS = {
  Food: '#f97316',
  Rent: '#a855f7',
  Transport: '#3b82f6',
  Subscriptions: '#06b6d4',
  Shopping: '#ec4899',
  Utilities: '#eab308',
  Entertainment: '#8b5cf6',
  Health: '#22c55e',
  Income: '#10b981',
  Other: '#6b7280',
}

export default function Dashboard({ transactions, corrections }) {
  const data = useMemo(() => {
    const cats = {}
    let totalSpend = 0
    const byMonth = {}

    transactions.forEach((t, i) => {
      const cat = corrections[i] || t.predicted_category
      const amt = parseFloat((t.amount || '').replace(/[$,]/g, ''))
      if (isNaN(amt)) return

      if (cat !== 'Income') {
        cats[cat] = (cats[cat] || 0) + amt
        totalSpend += amt
      }

      if (t.date) {
        const month = t.date.slice(0, 7)
        byMonth[month] = byMonth[month] || {}
        byMonth[month][cat] = (byMonth[month][cat] || 0) + amt
      }
    })

    return { byCategory: cats, totalSpend, byMonth }
  }, [transactions, corrections])

  if (Object.keys(data.byCategory).length === 0) return null

  const doughnutData = {
    labels: Object.keys(data.byCategory),
    datasets: [{
      data: Object.values(data.byCategory),
      backgroundColor: Object.keys(data.byCategory).map(c => CATEGORY_COLORS[c] || '#6b7280'),
      borderWidth: 0,
    }]
  }

  const monthKeys = Object.keys(data.byMonth).sort()
  const barData = monthKeys.length > 0 ? {
    labels: monthKeys,
    datasets: [{
      label: 'Spending',
      data: monthKeys.map(m =>
        Object.values(data.byMonth[m]).reduce((a, b) => a + b, 0)
      ),
      backgroundColor: '#10b981',
      borderRadius: 4,
    }]
  } : null

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-xs uppercase tracking-wider text-gray-500 font-semibold mb-1">Total Spend</h3>
        <p className="text-2xl font-bold text-gray-100">${data.totalSpend.toFixed(2)}</p>
        <p className="text-xs text-gray-500 mt-1">{transactions.length} transactions</p>
      </div>

      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-xs uppercase tracking-wider text-gray-500 font-semibold mb-3">Spending by Category</h3>
        <div className="flex items-center justify-center" style={{ height: 200 }}>
          {Object.keys(data.byCategory).length > 0 ? (
            <Doughnut
              data={doughnutData}
              options={{
                cutout: '65%',
                plugins: { legend: { display: false } },
                maintainAspectRatio: false,
              }}
            />
          ) : (
            <p className="text-gray-600 text-sm">No spend data</p>
          )}
        </div>
        <div className="mt-3 space-y-1">
          {Object.entries(data.byCategory)
            .sort((a, b) => b[1] - a[1])
            .map(([cat, amt]) => (
              <div key={cat} className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full inline-block" style={{ backgroundColor: CATEGORY_COLORS[cat] || '#6b7280' }} />
                  <span className="text-gray-400">{cat}</span>
                </div>
                <span className="text-gray-200 font-medium">${amt.toFixed(2)}</span>
              </div>
            ))}
        </div>
      </div>

      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-xs uppercase tracking-wider text-gray-500 font-semibold mb-3">Spending by Month</h3>
        <div style={{ height: 200 }}>
          {barData ? (
            <Bar
              data={barData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                  x: {
                    ticks: { color: '#6b7280', font: { size: 10 } },
                    grid: { display: false },
                  },
                  y: {
                    ticks: { color: '#6b7280', font: { size: 10 } },
                    grid: { color: '#1f2937' },
                  },
                },
              }}
            />
          ) : (
            <p className="text-gray-600 text-sm">No date data</p>
          )}
        </div>
      </div>
    </div>
  )
}
