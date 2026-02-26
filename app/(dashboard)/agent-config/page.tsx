'use client'

import { useState, useEffect, useRef } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Save, RotateCcw, Upload, CheckCircle, XCircle, Loader2 } from 'lucide-react'
import { getConfig, updatePrompt, uploadKnowledgeBase } from '@/lib/api'

export default function AgentConfigPage() {
  const [activeTab, setActiveTab] = useState('system-prompt')

  // System Prompt state
  const [systemPrompt, setSystemPrompt] = useState('')
  const [greetingMessage, setGreetingMessage] = useState('')
  const [originalPrompt, setOriginalPrompt] = useState('')
  const [originalGreeting, setOriginalGreeting] = useState('')
  const [promptLoading, setPromptLoading] = useState(true)
  const [promptSaving, setPromptSaving] = useState(false)
  const [promptStatus, setPromptStatus] = useState<{ type: 'success' | 'error'; message: string } | null>(null)

  // KB state
  const [kbLoaded, setKbLoaded] = useState(false)
  const [kbFile, setKbFile] = useState<File | null>(null)
  const [kbUploading, setKbUploading] = useState(false)
  const [kbStatus, setKbStatus] = useState<{ type: 'success' | 'error'; message: string } | null>(null)
  const kbFileRef = useRef<HTMLInputElement>(null)

  const tabs = [
    { id: 'system-prompt', label: 'System Prompt' },
    { id: 'knowledge-base', label: 'Knowledge Base' },
    { id: 'tools', label: 'Tools' },
  ]

  // Load current config on mount
  useEffect(() => {
    loadConfig()
  }, [])

  const loadConfig = async () => {
    setPromptLoading(true)
    try {
      const config = await getConfig()
      setSystemPrompt(config.system_prompt)
      setGreetingMessage(config.greeting_message)
      setOriginalPrompt(config.system_prompt)
      setOriginalGreeting(config.greeting_message)
      setKbLoaded(config.knowledge_base_loaded)
    } catch {
      setPromptStatus({ type: 'error', message: 'Failed to load config from backend. Is it running on port 5000?' })
    } finally {
      setPromptLoading(false)
    }
  }

  const handleSavePrompt = async () => {
    setPromptSaving(true)
    setPromptStatus(null)
    try {
      await updatePrompt({ system_prompt: systemPrompt, greeting_message: greetingMessage })
      setOriginalPrompt(systemPrompt)
      setOriginalGreeting(greetingMessage)
      setPromptStatus({ type: 'success', message: 'Prompt saved! New calls will use the updated prompt.' })
    } catch (err: unknown) {
      setPromptStatus({ type: 'error', message: err instanceof Error ? err.message : 'Failed to save' })
    } finally {
      setPromptSaving(false)
    }
  }

  const handleResetPrompt = () => {
    setSystemPrompt(originalPrompt)
    setGreetingMessage(originalGreeting)
    setPromptStatus(null)
  }

  const handleUploadKB = async () => {
    if (!kbFile) return
    setKbUploading(true)
    setKbStatus(null)
    try {
      const res = await uploadKnowledgeBase(kbFile)
      setKbStatus({ type: 'success', message: res.message || 'Knowledge base rebuilt successfully!' })
      setKbLoaded(true)
      setKbFile(null)
    } catch (err: unknown) {
      setKbStatus({ type: 'error', message: err instanceof Error ? err.message : 'Failed to upload' })
    } finally {
      setKbUploading(false)
    }
  }

  const hasPromptChanges = systemPrompt !== originalPrompt || greetingMessage !== originalGreeting

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Agent Configuration</h1>
        <p className="text-muted-foreground mt-1">Configure your AI agent&apos;s behavior, knowledge base, and tools</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-border">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
              activeTab === tab.id
                ? 'text-primary border-primary'
                : 'text-muted-foreground border-transparent hover:text-foreground'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="bg-card border border-border rounded-xl p-8">
        {activeTab === 'system-prompt' && (
          <div className="space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-2">System Prompt</h2>
              <p className="text-sm text-muted-foreground mb-4">
                Define your AI agent&apos;s personality, behavior, and instructions. Changes take effect on new calls.
              </p>
            </div>

            {/* Status message */}
            {promptStatus && (
              <div className={`flex items-center gap-2 p-3 rounded-lg border text-sm ${
                promptStatus.type === 'success'
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-950 dark:border-emerald-800 dark:text-emerald-200'
                  : 'bg-red-50 border-red-200 text-red-800 dark:bg-red-950 dark:border-red-800 dark:text-red-200'
              }`}>
                {promptStatus.type === 'success' ? <CheckCircle className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                {promptStatus.message}
              </div>
            )}

            {promptLoading ? (
              <div className="flex items-center gap-2 text-muted-foreground">
                <Loader2 className="w-4 h-4 animate-spin" />
                Loading current prompt...
              </div>
            ) : (
              <>
                <div>
                  <label className="block text-sm font-medium text-foreground mb-3">Greeting Message</label>
                  <Input
                    value={greetingMessage}
                    onChange={(e) => setGreetingMessage(e.target.value)}
                    placeholder="Hi there! This is Talksy calling..."
                    className="w-full"
                  />
                  <p className="text-xs text-muted-foreground mt-2">
                    First thing the agent says when the call connects.
                  </p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-foreground mb-3">Prompt Instructions</label>
                  <textarea
                    value={systemPrompt}
                    onChange={(e) => setSystemPrompt(e.target.value)}
                    className="w-full px-4 py-3 border border-border rounded-lg bg-background text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent resize-none font-mono text-sm"
                    rows={14}
                  ></textarea>
                  <p className="text-xs text-muted-foreground mt-2">
                    {systemPrompt.length} characters • Be specific about tone, behavior, and goals.
                  </p>
                </div>

                <div className="flex gap-3">
                  <Button onClick={handleSavePrompt} className="gap-2" disabled={promptSaving || !hasPromptChanges}>
                    {promptSaving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                    {promptSaving ? 'Saving...' : 'Save Changes'}
                  </Button>
                  <Button variant="outline" className="gap-2" onClick={handleResetPrompt} disabled={!hasPromptChanges}>
                    <RotateCcw className="w-4 h-4" />
                    Reset
                  </Button>
                </div>
              </>
            )}
          </div>
        )}

        {activeTab === 'knowledge-base' && (
          <div className="space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-2">Knowledge Base</h2>
              <p className="text-sm text-muted-foreground mb-4">
                Upload a TXT file with your FAQ, product info, or service details. The AI will use it to answer questions accurately.
              </p>
            </div>

            {/* KB Status */}
            <div className={`flex items-center gap-2 p-3 rounded-lg border text-sm ${
              kbLoaded
                ? 'bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-950 dark:border-emerald-800 dark:text-emerald-200'
                : 'bg-amber-50 border-amber-200 text-amber-800 dark:bg-amber-950 dark:border-amber-800 dark:text-amber-200'
            }`}>
              {kbLoaded ? <CheckCircle className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
              {kbLoaded ? 'Knowledge base is loaded and active' : 'No knowledge base loaded'}
            </div>

            {/* Upload status */}
            {kbStatus && (
              <div className={`flex items-center gap-2 p-3 rounded-lg border text-sm ${
                kbStatus.type === 'success'
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-950 dark:border-emerald-800 dark:text-emerald-200'
                  : 'bg-red-50 border-red-200 text-red-800 dark:bg-red-950 dark:border-red-800 dark:text-red-200'
              }`}>
                {kbStatus.type === 'success' ? <CheckCircle className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                {kbStatus.message}
              </div>
            )}

            {/* Upload area */}
            <input
              ref={kbFileRef}
              type="file"
              accept=".txt"
              className="hidden"
              onChange={(e) => setKbFile(e.target.files?.[0] || null)}
            />
            <div
              onClick={() => kbFileRef.current?.click()}
              className="border-2 border-dashed border-border rounded-lg p-12 text-center hover:border-primary transition-colors cursor-pointer"
            >
              {kbFile ? (
                <>
                  <CheckCircle className="w-10 h-10 mx-auto mb-3 text-emerald-500" />
                  <p className="text-sm font-medium text-foreground mb-1">{kbFile.name}</p>
                  <p className="text-xs text-muted-foreground">{(kbFile.size / 1024).toFixed(1)} KB — Click to change</p>
                </>
              ) : (
                <>
                  <Upload className="w-12 h-12 mx-auto mb-3 text-muted-foreground" />
                  <p className="text-sm font-medium text-foreground mb-1">Click to upload or drag and drop</p>
                  <p className="text-xs text-muted-foreground">TXT files — your FAQ, product catalog, service descriptions</p>
                </>
              )}
            </div>

            {kbFile && (
              <Button onClick={handleUploadKB} className="gap-2" disabled={kbUploading}>
                {kbUploading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
                {kbUploading ? 'Rebuilding knowledge base...' : 'Upload & Rebuild Knowledge Base'}
              </Button>
            )}
          </div>
        )}

        {activeTab === 'tools' && (
          <div className="space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-foreground mb-2">Tools</h2>
              <p className="text-sm text-muted-foreground mb-6">
                Tools your agent can access during calls. These are configured in the backend.
              </p>
            </div>

            <div className="space-y-3">
              {[
                { name: 'Schedule Consultation', description: 'Book a free consultation meeting with a potential client', enabled: true },
                { name: 'Send Marketing Brochure', description: 'Email the company brochure to a potential client', enabled: true },
              ].map((tool, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between p-4 rounded-lg bg-background border border-border"
                >
                  <div>
                    <p className="text-sm font-medium text-foreground">{tool.name}</p>
                    <p className="text-xs text-muted-foreground">{tool.description}</p>
                  </div>
                  <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-700">
                    Active
                  </span>
                </div>
              ))}
            </div>

            <p className="text-xs text-muted-foreground">
              To add or modify tools, edit <code className="font-mono bg-muted px-1 py-0.5 rounded">backend/tools.py</code>
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
