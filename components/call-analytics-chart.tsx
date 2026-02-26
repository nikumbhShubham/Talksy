'use client'

import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const data = [
  { day: 'Mon', calls: 45 },
  { day: 'Tue', calls: 52 },
  { day: 'Wed', calls: 38 },
  { day: 'Thu', calls: 61 },
  { day: 'Fri', calls: 55 },
  { day: 'Sat', calls: 48 },
  { day: 'Sun', calls: 62 },
]

export default function CallAnalyticsChart() {
  // Transform data for scatter chart
  const scatterData = data.map((item, index) => ({
    x: index,
    y: item.calls,
    day: item.day,
  }))

  return (
    <div className="bg-card border border-border rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-foreground">Call Analytics</h3>
          <p className="text-sm text-muted-foreground">7-day performance overview</p>
        </div>
        <div className="flex gap-2">
          <button className="px-3 py-1.5 text-sm bg-primary text-primary-foreground rounded-lg font-medium">Calls</button>
          <button className="px-3 py-1.5 text-sm bg-muted text-muted-foreground rounded-lg font-medium">Bookings</button>
        </div>
      </div>
      
      <ResponsiveContainer width="100%" height={240}>
        <ScatterChart margin={{ top: 20, right: 20, bottom: 60, left: 60 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
          <XAxis
            type="number"
            dataKey="x"
            domain={[0, 6]}
            tickFormatter={(value) => {
              const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
              return days[value] || ''
            }}
            tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
            axisLine={{ stroke: 'var(--border)' }}
          />
          <YAxis
            type="number"
            dataKey="y"
            domain={[0, 80]}
            tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
            axisLine={{ stroke: 'var(--border)' }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: 'var(--card)',
              border: `1px solid var(--border)`,
              borderRadius: '8px',
              padding: '8px',
            }}
            labelStyle={{ color: 'var(--foreground)' }}
            formatter={(value) => [`${value} calls`, 'Calls']}
            labelFormatter={(value) => {
              const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
              return days[value as number] || ''
            }}
          />
          <Scatter
            name="calls"
            data={scatterData}
            fill="var(--primary)"
            isAnimationActive={false}
          />
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  )
}
