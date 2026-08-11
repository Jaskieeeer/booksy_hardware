import { useAuthStore } from '../stores/auth'

// Redirects unauthenticated users to /login, and already-authenticated users
// away from /login to /dashboard. Role-based gating (e.g. non-admins hitting
// /admin) is out of scope for this pass — see CLAUDE.md.
export function authGuard(to) {
  const auth = useAuthStore()

  if (to.name !== 'login' && !auth.isAuthenticated) {
    return { name: 'login' }
  }

  if (to.name === 'login' && auth.isAuthenticated) {
    return { name: 'dashboard' }
  }
}
