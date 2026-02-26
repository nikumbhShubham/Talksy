'use client'

import { Download, Filter } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

const callLogs = [
  {
    contact: 'Sarah Johnson',
    phone: '+1 (555) 123-4567',
    campaign: 'Spring Promo',
    date: '1/20/2024 14:12',
    duration: '4:37',
    outcome: 'Booked',
  },
  {
    contact: 'Michael Chen',
    phone: '+1 (555) 234-5678',
    campaign: 'Follow up Q1',
    date: '1/20/2024 11:45',
    duration: '2:15',
    outcome: 'No answer',
  },
  {
    contact: 'Emily Davis',
    phone: '+1 (555) 345-6789',
    campaign: 'Spring Promo',
    date: '3/20/2024 12:10',
    duration: '6:48',
    outcome: 'Booked',
  },
  {
    contact: 'James Wilson',
    phone: '+1 (555) 456-7890',
    campaign: 'New Leads',
    date: '3/20/2024 11:30',
    duration: '1:23',
    outcome: 'Call out',
  },
  {
    contact: 'Lisa Anderson',
    phone: '+1 (555) 567-8901',
    campaign: 'Spring Promo',
    date: '2/10/2021 10:45',
    duration: '5:12',
    outcome: 'Booked',
  },
]

export default function ReportsPage() {
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Reports & Logs</h1>
          <p className="text-muted-foreground mt-1">Review call transcripts and performance data</p>
        </div>
        <Button className="gap-2">
          <Download className="w-4 h-4" />
          Export Report
        </Button>
      </div>

      {/* Filters */}
      <div className="flex gap-4 flex-wrap">
        <div className="flex-1 min-w-64">
          <Input
            type="text"
            placeholder="Search calls..."
            className="w-full"
          />
        </div>
        <div className="min-w-40">
          <select className="w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent appearance-none">
            <option>All Outcomes</option>
            <option>Booked</option>
            <option>No answer</option>
            <option>Call out</option>
          </select>
        </div>
        <div className="min-w-40">
          <select className="w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent appearance-none">
            <option>All Campaigns</option>
            <option>Spring Promo</option>
            <option>Follow up Q1</option>
            <option>New Leads</option>
          </select>
        </div>
        <Button variant="outline" className="gap-2">
          <Filter className="w-4 h-4" />
          Date Range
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
                <th className="px-6 py-4 text-left font-semibold text-foreground">Campaign</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Date & Time</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Duration</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Outcome</th>
                <th className="px-6 py-4 text-left font-semibold text-foreground">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {callLogs.map((log, i) => (
                <tr key={i} className="hover:bg-background transition-colors">
                  <td className="px-6 py-4 text-foreground font-medium">{log.contact}</td>
                  <td className="px-6 py-4 text-muted-foreground">{log.phone}</td>
                  <td className="px-6 py-4 text-muted-foreground">{log.campaign}</td>
                  <td className="px-6 py-4 text-muted-foreground">{log.date}</td>
                  <td className="px-6 py-4 text-muted-foreground">{log.duration}</td>
                  <td className="px-6 py-4">
                    <span
                      className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${
                        log.outcome === 'Booked'
                          ? 'bg-emerald-100 text-emerald-700'
                          : log.outcome === 'No answer'
                            ? 'bg-slate-100 text-slate-700'
                            : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {log.outcome}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <button className="text-primary hover:text-primary/80 font-medium">View</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="px-6 py-4 border-t border-border flex items-center justify-between bg-background">
          <p className="text-sm text-muted-foreground">Showing 5 of 5 calls</p>
          <div className="flex gap-2">
            <button className="px-3 py-2 text-sm border border-border rounded-lg text-muted-foreground hover:bg-muted transition-colors disabled:opacity-50">Previous</button>
            <button className="px-3 py-2 text-sm border border-border rounded-lg text-muted-foreground hover:bg-muted transition-colors disabled:opacity-50">Next</button>
          </div>
        </div>
      </div>
    </div>
  )
}
