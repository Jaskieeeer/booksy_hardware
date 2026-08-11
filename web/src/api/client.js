import { useAuthStore } from '../stores/auth'

// ?? (not ||) so a build-time VITE_API_BASE_URL="" — same-origin deploys,
// where the SPA is served by the API itself — is respected rather than
// falling through to the localhost dev default.
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

async function request(path, { method = 'GET', body, skipAuthRedirect = false } = {}) {
  const auth = useAuthStore()

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(auth.token ? { Authorization: `Bearer ${auth.token}` } : {}),
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  // /api/auth/login legitimately returns 401 for bad credentials, and
  // skipAuthRedirect callers (the bootstrap /api/me check in
  // stores/auth.js's init()) own their own clearToken() — neither of
  // those is a session expiring mid-use, so neither should hard-redirect.
  if (response.status === 401 && path !== '/api/auth/login' && !skipAuthRedirect) {
    auth.clearToken()
    window.location.href = '/login'
    throw new Error('Session expired, please log in again')
  }

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null)
    const err = new Error(errorBody?.detail || `Request failed with status ${response.status}`)
    err.status = response.status
    throw err
  }

  if (response.status === 204) return null
  return response.json()
}

export const api = {
  get: (path, options) => request(path, options),
  post: (path, body, options) => request(path, { ...options, method: 'POST', body }),
  delete: (path, options) => request(path, { ...options, method: 'DELETE' }),
}
