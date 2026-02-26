'use client'

import { useState, useRef, useEffect } from 'react'
import { Plus, Phone, Upload, CheckCircle, XCircle, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { makeCall, startBatchCall, getBatchStatus, getConfig } from '@/lib/api'
import type { BatchStatus } from '@/lib/api'

export default function CampaignsPage() {
  // Quick Call state
  const [phoneNumber, setPhoneNumber] = useState('')
  const [contactName, setContactName] = useState('')
  const [callLoading, setCallLoading] = useState(false)
  const [callResult, setCallResult] = useState<{ type: 'success' | 'error'; message: string } | null>(null)

  // Batch Call state
  const [csvFile, setCsvFile] = useState<File | null>(null)
  const [batchLoading, setBatchLoading] = useState(false)
  const [batchStatus, setBatchStatus] = useState<BatchStatus | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Config state
  const [twilioPhone, setTwilioPhone] = useState('')

  // Campaign form state
  const [campaignName, setCampaignName] = useState('')
  const [campaignDesc, setCampaignDesc] = useState('')
  const campaignFileRef = useRef<HTMLInputElement>(null)
  const [campaignFile, setCampaignFile] = useState<File | null>(null)

  useEffect(() => {
    getConfig().then(c => setTwilioPhone(c.twilio_phone)).catch(() => {})
  }, [])

  // Quick Call handler
  const handleQuickCall = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!phoneNumber.trim()) return
    setCallLoading(true)
    setCallResult(null)
    try {
      const res = await makeCall(phoneNumber.trim())
      setCallResult({ type: 'success', message: `Call initiated! SID: ${res.call_sid}` })
      setPhoneNumber('')
      setContactName('')
    } catch (err: unknown) {
      setCallResult({ type: 'error', message: err instanceof Error ? err.message : 'Failed to initiate call' })
    } finally {
      setCallLoading(false)
    }
  }

  // CSV Batch handler
  const handleBatchCall = async (e: React.FormEvent) => {
    e.preventDefault()
    const file = campaignFile || csvFile
    if (!file) return
    setBatchLoading(true)
    setBatchStatus(null)
    try {
      const res = await startBatchCall(file)
      // Start polling for status
      pollBatchStatus(res.batch_id)
    } catch (err: unknown) {
      setBatchStatus(null)
      setCallResult({ type: 'error', message: err instanceof Error ? err.message : 'Batch call failed' })
      setBatchLoading(false)
    }
  }

  const pollBatchStatus = (batchId: string) => {
    const interval = setInterval(async () => {
      try {
        const status = await getBatchStatus(batchId)
        setBatchStatus(status)
        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(interval)
          setBatchLoading(false)
        }
      } catch {
        clearInterval(interval)
        setBatchLoading(false)
      }
    }, 2000)
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Campaign Management</h1>
          <p className="text-muted-foreground mt-1">Create and manage your call campaigns</p>
        </div>
      </div>

      {/* Status message */}
      {callResult && (
        <div className={`flex items-center gap-2 p-4 rounded-lg border ${
          callResult.type === 'success'
            ? 'bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-950 dark:border-emerald-800 dark:text-emerald-200'
            : 'bg-red-50 border-red-200 text-red-800 dark:bg-red-950 dark:border-red-800 dark:text-red-200'
        }`}>
          {callResult.type === 'success' ? <CheckCircle className="w-5 h-5" /> : <XCircle className="w-5 h-5" />}
          <span className="text-sm">{callResult.message}</span>
          <button onClick={() => setCallResult(null)} className="ml-auto text-xs opacity-60 hover:opacity-100">✕</button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Create Campaign Form */}
        <div className="lg:col-span-1">
          <div className="bg-card border border-border rounded-xl p-6">
            <h2 className="text-lg font-semibold text-foreground mb-6">Create New Campaign</h2>
            <form className="space-y-4" onSubmit={handleBatchCall}>
              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Campaign Name</label>
                <Input
                  type="text"
                  placeholder="e.g., Summer Sale 2024"
                  className="w-full"
                  value={campaignName}
                  onChange={(e) => setCampaignName(e.target.value)}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Description</label>
                <textarea
                  placeholder="Brief description of this campaign..."
                  className="w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent resize-none"
                  rows={3}
                  value={campaignDesc}
                  onChange={(e) => setCampaignDesc(e.target.value)}
                ></textarea>
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Twilio Number</label>
                <div className="relative">
                  <Phone className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                  <div className="w-full pl-10 pr-3 py-2 border border-border rounded-lg bg-background text-foreground text-sm">
                    {twilioPhone || 'Loading...'}
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Upload Contacts (CSV)</label>
                <input
                  ref={campaignFileRef}
                  type="file"
                  accept=".csv"
                  className="hidden"
                  onChange={(e) => setCampaignFile(e.target.files?.[0] || null)}
                />
                <div
                  onClick={() => campaignFileRef.current?.click()}
                  className="border-2 border-dashed border-border rounded-lg p-6 text-center hover:border-primary transition-colors cursor-pointer"
                >
                  {campaignFile ? (
                    <>
                      <CheckCircle className="w-8 h-8 mx-auto mb-2 text-emerald-500" />
                      <p className="text-sm font-medium text-foreground">{campaignFile.name}</p>
                      <p className="text-xs text-muted-foreground">{(campaignFile.size / 1024).toFixed(1)} KB</p>
                    </>
                  ) : (
                    <>
                      <Upload className="w-10 h-10 mx-auto mb-2 text-muted-foreground" />
                      <p className="text-sm font-medium text-foreground">Click to upload CSV</p>
                      <p className="text-xs text-muted-foreground">CSV with phone, name columns</p>
                    </>
                  )}
                </div>
              </div>

              <Button type="submit" className="w-full gap-2" disabled={!campaignFile || batchLoading}>
                {batchLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />}
                {batchLoading ? 'Calling...' : 'Start Campaign'}
              </Button>
            </form>
          </div>
        </div>

        {/* Quick Call */}
        <div className="lg:col-span-1">
          <div className="bg-card border border-border rounded-xl p-6">
            <h2 className="text-lg font-semibold text-foreground mb-6">Quick Call</h2>
            <p className="text-sm text-muted-foreground mb-6">Make a manual call instantly</p>

            <form className="space-y-4" onSubmit={handleQuickCall}>
              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Phone Number</label>
                <Input
                  type="tel"
                  placeholder="+919876543210"
                  className="w-full"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Contact Name (optional)</label>
                <Input
                  type="text"
                  placeholder="John Doe"
                  className="w-full"
                  value={contactName}
                  onChange={(e) => setContactName(e.target.value)}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-foreground mb-2">Calling From</label>
                <div className="w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground text-sm">
                  {twilioPhone || 'Loading...'}
                </div>
              </div>

              <Button type="submit" className="w-full gap-2 bg-primary hover:bg-primary/90" disabled={callLoading || !phoneNumber.trim()}>
                {callLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Phone className="w-4 h-4" />}
                {callLoading ? 'Calling...' : 'Initiate Call'}
              </Button>
            </form>
          </div>
        </div>

        {/* Batch Status / Active Campaigns */}
        <div className="lg:col-span-1">
          <div className="bg-card border border-border rounded-xl p-6">
            <h2 className="text-lg font-semibold text-foreground mb-4">
              {batchStatus ? 'Batch Progress' : 'Quick Start'}
            </h2>

            {batchStatus ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Status</span>
                  <span className={`text-sm font-medium px-2.5 py-1 rounded-full ${
                    batchStatus.status === 'completed'
                      ? 'bg-emerald-100 text-emerald-700'
                      : batchStatus.status === 'running'
                        ? 'bg-blue-100 text-blue-700'
                        : 'bg-red-100 text-red-700'
                  }`}>
                    {batchStatus.status}
                  </span>
                </div>

                {/* Progress bar */}
                <div>
                  <div className="flex justify-between text-xs text-muted-foreground mb-1">
                    <span>{batchStatus.completed + batchStatus.failed} / {batchStatus.total} calls</span>
                    <span>{Math.round(((batchStatus.completed + batchStatus.failed) / batchStatus.total) * 100)}%</span>
                  </div>
                  <div className="w-full h-2 bg-muted rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary rounded-full transition-all duration-500"
                      style={{ width: `${((batchStatus.completed + batchStatus.failed) / batchStatus.total) * 100}%` }}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 rounded-lg bg-background border border-border text-center">
                    <p className="text-lg font-semibold text-emerald-600">{batchStatus.completed}</p>
                    <p className="text-xs text-muted-foreground">Completed</p>
                  </div>
                  <div className="p-3 rounded-lg bg-background border border-border text-center">
                    <p className="text-lg font-semibold text-red-600">{batchStatus.failed}</p>
                    <p className="text-xs text-muted-foreground">Failed</p>
                  </div>
                </div>

                {/* Individual results */}
                {batchStatus.results && batchStatus.results.length > 0 && (
                  <div className="space-y-2 max-h-40 overflow-y-auto">
                    {batchStatus.results.map((r, i) => (
                      <div key={i} className="flex items-center justify-between p-2 rounded bg-background text-xs">
                        <span className="text-foreground">{r.name || r.phone}</span>
                        <span className={r.status === 'called' ? 'text-emerald-600' : 'text-red-600'}>
                          {r.status}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div className="space-y-3">
                <div className="p-3 rounded-lg bg-background border border-border">
                  <p className="text-sm font-medium text-foreground">📞 Quick Call</p>
                  <p className="text-xs text-muted-foreground mt-1">Enter a phone number and call instantly</p>
                </div>
                <div className="p-3 rounded-lg bg-background border border-border">
                  <p className="text-sm font-medium text-foreground">📋 CSV Campaign</p>
                  <p className="text-xs text-muted-foreground mt-1">Upload a CSV to call multiple contacts</p>
                </div>
                <div className="p-3 rounded-lg bg-background border border-border">
                  <p className="text-sm font-medium text-foreground">📊 CSV Format</p>
                  <p className="text-xs text-muted-foreground mt-1 font-mono">phone,name<br />+919876543210,John</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
