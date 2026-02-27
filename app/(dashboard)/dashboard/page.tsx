'use client'

import { useState, useEffect } from 'react'
import StatCard from '@/components/stat-card'
import { TrendingUp, Phone, Clock, CheckCircle, XCircle, CheckCircle2, Loader2 } from 'lucide-react'
import { getConfig, getCallStats } from '@/lib/api'
import type { CallStats } from '@/lib/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function DashboardPage() {
  const [systemStatus, setSystemStatus] = useState<'loading' | 'healthy' | 'degraded'>('loading')
  const [statusMessage, setStatusMessage] = useState('Checking...')
  const [stats, setStats] = useState<CallStats | null>(null)
  const [statsLoading, setStatsLoading] = useState(true)

  useEffect(() => {
    // Fetch config for system status
    getConfig()
      .then((config) => {
        if (config.knowledge_base_loaded) {
          setSystemStatus('healthy')
          setStatusMessage('All systems operational')
        } else {
          setSystemStatus('degraded')
          setStatusMessage('Knowledge base not loaded')
        }
      })
      .catch(() => {
        setSystemStatus('degraded')
        setStatusMessage('Backend not reachable')
      })

    // Fetch call stats
    getCallStats()
      .then((data) => {
        setStats(data)
        setStatsLoading(false)
      })
      .catch(() => {
        setStatsLoading(false)
      })
  }, [])

  // Format chart data
  const chartData = stats?.daily_calls.map((d) => ({
    day: new Date(d.date).toLocaleDateString('en-US', { weekday: 'short' }),
    calls: d.calls,
  })) || []

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Dashboard</h1>
        <p className="text-muted-foreground mt-1">Welcome back! Here&apos;s your call performance overview.</p>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Booking Rate"
          value={statsLoading ? '...' : `${stats?.booking_rate || 0}%`}
          change={statsLoading ? '' : `${stats?.bookings_count || 0} bookings`}
          changeType="positive"
          icon={TrendingUp}
          subtext={statsLoading ? 'Loading...' : `of ${stats?.completed_calls || 0} calls`}
          accentColor="rgb(79, 172, 254)"
        />
        <StatCard
          title="Total Calls"
          value={statsLoading ? '...' : `${stats?.total_calls || 0}`}
          change={statsLoading ? '' : `${stats?.completed_calls || 0} completed`}
          changeType="positive"
          icon={Phone}
          subtext="all time"
          accentColor="rgb(59, 130, 246)"
        />
        <StatCard
          title="Avg Duration"
          value={statsLoading ? '...' : stats?.avg_duration_display || '0:00'}
          change=""
          changeType="neutral"
          icon={Clock}
          subtext="per call"
          accentColor="rgb(168, 85, 247)"
        />
        <StatCard
          title="System Status"
          value={systemStatus === 'loading' ? 'Checking...' : systemStatus === 'healthy' ? 'Healthy' : 'Degraded'}
          change={statusMessage}
          changeType={systemStatus === 'healthy' ? 'neutral' : 'negative'}
          icon={systemStatus === 'healthy' ? CheckCircle : XCircle}
          subtext={systemStatus === 'healthy' ? 'Backend connected' : 'Check backend'}
          accentColor={systemStatus === 'healthy' ? 'rgb(34, 197, 94)' : 'rgb(239, 68, 68)'}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Call Analytics Chart */}
        <div className="lg:col-span-2">
          <div className="bg-card border border-border rounded-xl p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="text-lg font-semibold text-foreground">Call Analytics</h3>
                <p className="text-sm text-muted-foreground">Daily call volume</p>
              </div>
            </div>

            {chartData.length > 0 ? (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={chartData} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                  <XAxis
                    dataKey="day"
                    tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
                    axisLine={{ stroke: 'var(--border)' }}
                  />
                  <YAxis
                    tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
                    axisLine={{ stroke: 'var(--border)' }}
                    allowDecimals={false}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'var(--card)',
                      border: '1px solid var(--border)',
                      borderRadius: '8px',
                      padding: '8px',
                    }}
                  />
                  <Bar dataKey="calls" fill="var(--primary)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-60 text-muted-foreground text-sm">
                {statsLoading ? (
                  <div className="flex items-center gap-2">
                    <Loader2 className="w-4 h-4 animate-spin" /> Loading chart...
                  </div>
                ) : (
                  'No call data yet. Make some calls to see analytics!'
                )}
              </div>
            )}
          </div>
        </div>

        {/* Quick Stats */}
        <div className="bg-card border border-border rounded-xl p-6">
          <h3 className="text-lg font-semibold text-foreground mb-6">Call Summary</h3>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Total Calls</span>
              <span className="text-sm font-semibold text-foreground">{stats?.total_calls || 0}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Consultations Booked</span>
              <span className="text-sm font-semibold text-emerald-600">{stats?.bookings_count || 0}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Booking Rate</span>
              <span className="text-sm font-semibold text-foreground">{stats?.booking_rate || 0}%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Avg Duration</span>
              <span className="text-sm font-semibold text-foreground">{stats?.avg_duration_display || '0:00'}</span>
            </div>
          </div>

          {/* Progress bar for booking rate */}
          <div className="mt-6 pt-4 border-t border-border">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-foreground">Booking Conversion</span>
              <span className="text-sm font-semibold text-foreground">{stats?.booking_rate || 0}%</span>
            </div>
            <div className="h-2 bg-muted rounded-full overflow-hidden">
              <div
                className="h-full bg-primary transition-all duration-500"
                style={{ width: `${Math.min(stats?.booking_rate || 0, 100)}%` }}
              ></div>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-card border border-border rounded-xl p-6">
        <h3 className="text-lg font-semibold text-foreground mb-6">Recent Call Activity</h3>
        <p className="text-sm text-muted-foreground mb-4">Latest calls from your campaigns</p>

        {stats?.recent_activity && stats.recent_activity.length > 0 ? (
          <div className="space-y-4">
            {stats.recent_activity.map((activity, i) => (
              <div
                key={i}
                className="flex items-center justify-between p-3 rounded-lg bg-background border border-border hover:border-primary hover:shadow-sm transition-all"
              >
                <div className="flex items-center gap-3 flex-1">
                  <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
                    {activity.outcome === 'booked' ? (
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                    ) : (
                      <Phone className="w-5 h-5 text-blue-600" />
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-foreground">{activity.contact}</p>
                    <span className="text-xs text-muted-foreground">{activity.phone}</span>
                  </div>
                </div>
                <div className="flex items-center gap-3 ml-4">
                  <span
                    className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${
                      activity.outcome === 'booked'
                        ? 'bg-emerald-100 text-emerald-700'
                        : activity.outcome === 'completed'
                          ? 'bg-blue-100 text-blue-700'
                          : 'bg-amber-100 text-amber-700'
                    }`}
                  >
                    {activity.outcome === 'booked' ? 'Booked' : activity.outcome === 'completed' ? 'Completed' : 'In Progress'}
                  </span>
                  <span className="text-xs text-muted-foreground whitespace-nowrap">{activity.time_ago}</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-muted-foreground text-sm">
            {statsLoading ? (
              <div className="flex items-center justify-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin" /> Loading activity...
              </div>
            ) : (
              'No recent activity. Make some calls to see them here!'
            )}
          </div>
        )}
      </div>
    </div>
  )
}
