'use client'

import { useState, useEffect } from 'react'
import StatCard from '@/components/stat-card'
import CallAnalyticsChart from '@/components/call-analytics-chart'
import MonthlyGoalCard from '@/components/monthly-goal-card'
import RecentActivityCard from '@/components/recent-activity-card'
import { TrendingUp, Phone, Clock, CheckCircle, XCircle } from 'lucide-react'
import { getConfig } from '@/lib/api'

export default function DashboardPage() {
  const [systemStatus, setSystemStatus] = useState<'loading' | 'healthy' | 'degraded'>('loading')
  const [statusMessage, setStatusMessage] = useState('Checking...')

  useEffect(() => {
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
  }, [])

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
          value="73.2%"
          change="+3.2%"
          changeType="positive"
          icon={TrendingUp}
          subtext="from last week"
          accentColor="rgb(79, 172, 254)"
        />
        <StatCard
          title="Total Calls"
          value="341"
          change="+12"
          changeType="positive"
          icon={Phone}
          subtext="from yesterday"
          accentColor="rgb(59, 130, 246)"
        />
        <StatCard
          title="Avg Duration"
          value="4:28"
          change="+0.34 min"
          changeType="positive"
          icon={Clock}
          subtext="from last week"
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
        <div className="lg:col-span-2">
          <CallAnalyticsChart />
        </div>
        <MonthlyGoalCard />
      </div>

      {/* Recent Activity */}
      <RecentActivityCard />
    </div>
  )
}
