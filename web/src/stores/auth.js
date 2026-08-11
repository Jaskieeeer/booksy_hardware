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

    // No backend call: JWT is stateless (no server-side session per
    // CLAUDE.md), and /api/auth/logout was removed — see the docs audit.
    // Logging out just discards the local token.
    logout() {
      this.clearToken()
    },
  },
})
