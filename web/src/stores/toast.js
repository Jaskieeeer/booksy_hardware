import { defineStore } from 'pinia'

let nextId = 1

export const useToast = defineStore('toast', {
  state: () => ({
    messages: [],
  }),

  actions: {
    show(text, type = 'success', duration = 3000) {
      const id = nextId++
      this.messages.push({ id, text, type })
      setTimeout(() => this.dismiss(id), duration)
    },

    dismiss(id) {
      this.messages = this.messages.filter((message) => message.id !== id)
    },
  },
})
