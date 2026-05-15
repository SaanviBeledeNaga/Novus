// frontend/src/utils/api.js — API client for the FastAPI backend

const API_BASE = 'http://127.0.0.1:8000/api'
const API_KEY = import.meta.env.VITE_API_KEY || 'dev-secret-key-change-in-production'

const headers = () => ({
  'Content-Type': 'application/json',
  'X-API-Key': API_KEY,
})

export async function sendQuery({ query, sessionId, userId = 'user-001', topK, webSearch = false }) {
  const body = { query, session_id: sessionId, user_id: userId, web_search: webSearch }
  if (topK) body.top_k = topK

  const res = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify(body),
  })

  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `API error: ${res.status}`)
  }
  return res.json()
}

export async function sendFeedback({ queryId, rating, comment, userId = 'user-001' }) {
  const res = await fetch(`${API_BASE}/feedback`, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify({ query_id: queryId, rating, comment, user_id: userId }),
  })
  if (!res.ok) throw new Error(`Feedback error: ${res.status}`)
  return res.json()
}

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`, { headers: headers() })
  if (!res.ok) throw new Error('Health check failed')
  return res.json()
}

export async function triggerIngest({ documentsPath, resetCollection = false }) {
  const res = await fetch(`${API_BASE}/ingest`, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify({ documents_path: documentsPath, reset_collection: resetCollection }),
  })
  if (!res.ok) throw new Error('Ingest failed')
  return res.json()
}

export async function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)

  const res = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    headers: {
      'X-API-Key': API_KEY,
      // Note: Content-Type is set automatically by the browser for FormData
    },
    body: formData,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Upload failed')
  }
  return res.json()
}
