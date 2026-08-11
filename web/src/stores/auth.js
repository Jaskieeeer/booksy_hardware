import { defineStore } from 'pinia'
import { api } from '../api/client'

const TOKEN_STORAGE_KEY = 'booksy_token'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_STORAGE_KEY),
    user: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
  },

  actions: {
    setToken(token) {
      this.token = token
      if (token) {
        localStorage.setItem(TOKEN_STORAGE_KEY, token)
      } else {
        localStorage.removeItem(TOKEN_STORAGE_KEY)
      }
    },

    clearToken() {
      this.setToken(null)
      this.user = null
    },

    async login(email, password) {
      const { access_token } = await api.post('/api/auth/login', { email, password })
      this.setToken(access_token)
      this.user = await api.get('/api/me')
    },

    // Rehydrates `user` from a token that survived a page reload (state
    // held only in memory otherwise). Owns its own failure handling — via
    // skipAuthRedirect — rather than the client's global 401 interceptor,
    // so an expired/invalid token clears quietly instead of hard-redirecting
    // mid-bootstrap, before the router has even rendered a first view.
    async init() {
      if (this.token && !this.user) {
        try {
          this.user = await api.get('/api/me', { skipAuthRedirect: true })
        } catch (err) {
          if (err.status === 401) {
            this.clearToken()
          }
          // else: network error / 5xx — token may still be valid, leave it
          // alone. user stays null; a real API call later will surface the
          // problem (and retry naturally on next reload/action) rather than
          // logging someone out for a transient backend hiccup.
        }
      }
    },

    // No backend call: JWT is stateless (no server-side session per
    // CLAUDE.md), and /api/auth/logout was removed — see the docs audit.
    // Logging out just discards the local token.
    logout() {
      this.clearToken()
    },
  },
})
