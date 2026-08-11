<script setup>
import { ref } from 'vue'
import { api } from '../api/client'
import { useInventory } from '../stores/inventory'
import { useToast } from '../stores/toast'

const props = defineProps({
  device: {
    type: Object,
    required: true,
  },
})

const inventory = useInventory()
const toast = useToast()
const submitting = ref(false)

async function handleDelete() {
  // Destructive, no undo — confirm before firing.
  const confirmed = window.confirm(`Delete "${props.device.name}"? This cannot be undone.`)
  if (!confirmed) return

  submitting.value = true
  try {
    await api.delete(`/api/hardware/${props.device.id}`)
    inventory.removeItem(props.device.id)
    toast.show(`Deleted "${props.device.name}"`, 'success')
  } catch (err) {
    toast.show(err.message, 'error')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <button type="button" class="delete-button" :disabled="submitting" @click="handleDelete">
    {{ submitting ? 'Deleting…' : 'Delete' }}
  </button>
</template>

<style scoped>
.delete-button {
  padding: 4px 12px;
  border: 1px solid var(--error);
  border-radius: 4px;
  background: transparent;
  color: var(--error);
  font-size: 13px;
  cursor: pointer;
}

.delete-button:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
