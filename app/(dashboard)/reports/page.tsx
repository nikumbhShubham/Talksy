'use client'

import { useState, useEffect, useCallback } from 'react'
import { Download, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { getCallHistory } from '@/lib/api'
import type { CallLog } from '@/lib/api'

export default function ReportsPage() {
  const [logs, setLogs] = useState<CallLog[]>([])
  const [loading, setLoading] = useState(true)
  const [outcomeFilter, setOutcomeFilter] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')

  const fetchLogs = useCallback(async () => {
    setLoading(true)
    try {
      const data = await getCallHistory({
        limit: 50,
        outcome: outcomeFilter,
        search: searchQuery || undefined,
      })
      setLogs(data)
    } catch {
      // Backend not reachable — show empty
      setLogs([])
    } finally {
      setLoading(false)
    }
  }, [outcomeFilter, searchQuery])

  useEffect(() => {
    fetchLogs()
  }, [fetchLogs])

  // Format duration from seconds to M:SS
  const formatDuration = (seconds: number | null) => {
    if (!seconds) return '—'
    const min = Math.floor(seconds / 60)
    const sec = seconds % 60
    return `${min}:${sec.toString().padStart(2, '0')}`
  }

  // Format date
  const formatDate = (iso: string) => {
    try {
      return new Date(iso).toLocaleString('en-IN', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      })
    } catch {
      return iso
    }
  }

  // Outcome badge color
  const getOutcomeBadge = (outcome: string) => {
    switch (outcome) {
      case 'booked':
        return 'bg-emerald-100 text-emerald-700'
      case 'completed':
        return 'bg-blue-100 text-blue-700'
      case 'in-progress':
        return 'bg-amber-100 text-amber-700'
      case 'no-answer':
        return 'bg-slate-100 text-slate-700'
      case 'busy':
        return 'bg-orange-100 text-orange-700'
      case 'failed':
      case 'canceled':
        return 'bg-red-100 text-red-700'
      default:
        return 'bg-slate-100 text-slate-700'
    }
  }

  // Export as CSV
  const exportCSV = () => {
    const headers = ['Contact', 'Phone', 'Date', 'Duration', 'Outcome', 'Booked', 'Brochure Sent']
    const rows = logs.map((log) => [
      log.contact_name || 'Unknown',
      log.to_number,
      log.started_at,
      formatDuration(log.duration_seconds),
      log.outcome,
      log.consultation_booked ? 'Yes' : 'No',
      log.brochure_sent ? 'Yes' : 'No',
    ])

    const csv = [headers, ...rows].map((row) => row.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `call-report-${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Reports &amp; Logs</h1>
          <p className="text-muted-foreground mt-1">Review call history and performance data</p>
        </div>
        <Button className="gap-2" onClick={exportCSV} disabled={logs.length === 0}>
          <Download className="w-4 h-4" />
          Export CSV
        </Button>
      </div>

      {/* Filters */}
      <div className="flex gap-4 flex-wrap">
        <div className="flex-1 min-w-64">
          <Input
            type="text"
            placeholder="Search by name or phone..."
            className="w-full"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
        <div className="min-w-40">
          <select
            className="w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent appearance-none"
            value={outcomeFilter}
            onChange={(e) => setOutcomeFilter(e.target.value)}
          >
            <option value="all">All Outcomes</option>
            <option value="booked">Booked</option>
            <option value="completed">Completed</option>
            <option value="no-answer">No Answer</option>
            <option value="busy">Busy</option>
            <option value="failed">Failed</option>
            <option value="in-progress">In Progress</option>
          </select>
        </div>
        <Button variant="outline" className="gap-2" onClick={fetchLogs}>
          Refresh
        </Button>
      </div>

      {/* Table */}
      <div className="bg-card border border-border rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-background">
                <th className="px-6 py-4 text-left font-semibold text-foreground">Contact</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Phone</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Direction</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Date &amp; Time</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Duration</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Outcome</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Tools Used</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {loading ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-muted-foreground">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 className="w-4 h-4 animate-spin" /> Loading call logs...
                    </div>
                  </td>
                </tr>
              ) : logs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-muted-foreground">
                    {searchQuery || outcomeFilter !== 'all'
                      ? 'No calls match your filters.'
                      : 'No call history yet. Make some calls to see logs here!'}
                  </td>
                </tr>
              ) : (
                logs.map((log, i) => (
                  <tr key={i} className="hover:bg-background transition-colors">
                    <td className="px-6 py-4 text-foreground font-medium">
                      {log.contact_name || 'Unknown'}
                    </td>
                    <td className="px-6 py-4 text-muted-foreground">
                      {log.to_number}
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${
                        log.direction === 'outbound' ? 'bg-blue-50 text-blue-700' : 'bg-purple-50 text-purple-700'
                      }`}>
                        {log.direction === 'outbound' ? '↗ Out' : '↙ In'}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-muted-foreground">
                      {formatDate(log.started_at)}
                    </td>
                    <td className="px-6 py-4 text-muted-foreground">
                      {formatDuration(log.duration_seconds)}
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${getOutcomeBadge(log.outcome)}`}>
                        {log.outcome === 'booked' ? 'Booked' : log.outcome === 'completed' ? 'Completed' : log.outcome === 'in-progress' ? 'In Progress' : log.outcome}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex gap-1">
                        {log.consultation_booked && (
                          <span className="inline-flex items-center px-2 py-0.5 rounded text-xs bg-emerald-50 text-emerald-700">📅 Booked</span>
                        )}
                        {log.brochure_sent && (
                          <span className="inline-flex items-center px-2 py-0.5 rounded text-xs bg-blue-50 text-blue-700">📧 Brochure</span>
                        )}
                        {!log.consultation_booked && !log.brochure_sent && (
                          <span className="text-xs text-muted-foreground">—</span>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-border flex items-center justify-between bg-background">
          <p className="text-sm text-muted-foreground">
            Showing {logs.length} call{logs.length !== 1 ? 's' : ''}
          </p>
        </div>
      </div>
    </div>
  )
}
