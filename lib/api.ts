// lib/api.ts — Central API client for the Talksy backend

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

// --- Types ---

export interface AppConfig {
  system_prompt: string;
  greeting_message: string;
  knowledge_base_loaded: boolean;
  twilio_phone: string;
}

export interface CallResponse {
  status: string;
  message: string;
  call_sid?: string;
}

export interface BatchResponse {
  status: string;
  batch_id: string;
  total_contacts: number;
}

export interface BatchStatus {
  batch_id: string;
  status: string;
  total: number;
  completed: number;
  failed: number;
  results: Array<{
    phone: string;
    name: string;
    status: string;
    call_sid?: string;
    error?: string;
  }>;
}

// --- API Functions ---

export async function getConfig(): Promise<AppConfig> {
  const res = await fetch(`${API_BASE}/config/current`);
  if (!res.ok) throw new Error(`Failed to fetch config: ${res.status}`);
  return res.json();
}

export async function makeCall(toNumber: string): Promise<CallResponse> {
  const res = await fetch(`${API_BASE}/make_call`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ to_number: toNumber }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: 'Unknown error' }));
    throw new Error(err.error || `Call failed: ${res.status}`);
  }
  return res.json();
}

export async function startBatchCall(file: File): Promise<BatchResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/batch_call`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: 'Unknown error' }));
    throw new Error(err.error || `Batch call failed: ${res.status}`);
  }
  return res.json();
}

export async function getBatchStatus(batchId: string): Promise<BatchStatus> {
  const res = await fetch(`${API_BASE}/batch_status/${batchId}`);
  if (!res.ok) throw new Error(`Failed to get batch status: ${res.status}`);
  return res.json();
}

export async function updatePrompt(data: {
  system_prompt?: string;
  greeting_message?: string;
}): Promise<{ status: string }> {
  const res = await fetch(`${API_BASE}/config/prompt`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`Failed to update prompt: ${res.status}`);
  return res.json();
}

export async function uploadKnowledgeBase(file: File): Promise<{ status: string; message: string }> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/config/knowledge-base`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: 'Unknown error' }));
    throw new Error(err.error || `KB upload failed: ${res.status}`);
  }
  return res.json();
}

// --- Call History & Stats ---

export interface CallLog {
  call_sid: string;
  direction: string;
  to_number: string;
  contact_name: string;
  started_at: string;
  ended_at: string | null;
  duration_seconds: number | null;
  outcome: string;
  tools_used: string[];
  consultation_booked: boolean;
  brochure_sent: boolean;
}

export interface CallStats {
  total_calls: number;
  avg_duration_seconds: number;
  avg_duration_display: string;
  booking_rate: number;
  bookings_count: number;
  completed_calls: number;
  daily_calls: Array<{ date: string; calls: number }>;
  recent_activity: Array<{
    contact: string;
    phone: string;
    outcome: string;
    time_ago: string;
  }>;
}

export async function getCallHistory(params?: {
  limit?: number;
  outcome?: string;
  search?: string;
}): Promise<CallLog[]> {
  const query = new URLSearchParams();
  if (params?.limit) query.set('limit', String(params.limit));
  if (params?.outcome) query.set('outcome', params.outcome);
  if (params?.search) query.set('search', params.search);
  const res = await fetch(`${API_BASE}/calls/history?${query.toString()}`);
  if (!res.ok) throw new Error(`Failed to fetch call history: ${res.status}`);
  return res.json();
}

export async function getCallStats(): Promise<CallStats> {
  const res = await fetch(`${API_BASE}/calls/stats`);
  if (!res.ok) throw new Error(`Failed to fetch call stats: ${res.status}`);
  return res.json();
}
