import { defineStore } from 'pinia'
import { api } from '../api/client'

// Single fetched hardware list shared across views — Dashboard renders it
// directly, and My Rentals filters it client-side to the current user's
// assigned devices rather than hitting a dedicated endpoint (see ui-map.md).
export const useInventory = defineStore('inventory', {
  state: () => ({
    items: [],
    loading: false,
    error: null,
  }),

  actions: {
    async fetch() {
      this.loading = true
      this.error = null
      try {
        this.items = await api.get('/api/hardware')
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    },

    // Merges a fresh row (e.g. a rent/return response, which already
    // reflects the authoritative post-write state) into the cached list
    // in place, so callers don't need a full refetch for one row's change.
    patchItem(id, patch) {
      const index = this.items.findIndex((item) => item.id === id)
      if (index !== -1) {
        this.items[index] = { ...this.items[index], ...patch }
      }
    },

    addItem(item) {
      this.items.push(item)
    },

    removeItem(id) {
      this.items = this.items.filter((item) => item.id !== id)
    },
  },
})
