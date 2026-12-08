// Single place for all calls to api-service, so every view/component uses
// the same base URL and error handling instead of scattering fetch() calls.
// api-service is the frontend's only backend entry point — it proxies to
// rag-service internally, keeping that boundary out of the frontend's
// concern.
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!response.ok) {
    throw new Error(`API error ${response.status}: ${await response.text()}`)
  }
  return response.json()
}

export function listProjects() {
  return request('/api/projects')
}

export function getProject(slug) {
  return request(`/api/projects/${slug}`)
}

export function sendChatMessage(message) {
  return request('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message }),
  })
}
