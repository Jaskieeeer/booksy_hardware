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

async function handleRent() {
  submitting.value = true
  try {
    const updated = await api.post(`/api/hardware/${props.device.id}/rent`)
    inventory.patchItem(props.device.id, updated)
    toast.show(`Rented "${updated.name}"`, 'success')
  } catch (err) {
    toast.show(err.message, 'error')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <button
    type="button"
    class="rent-button"
    :disabled="device.status !== 'Available' || submitting"
    @click="handleRent"
  >
    {{ submitting ? 'Renting…' : 'Rent' }}
  </button>
</template>

<style scoped>
.rent-button {
  padding: 4px 12px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--accent);
  color: #fff;
  font-size: 13px;
  cursor: pointer;
}

.rent-button:disabled {
  background: var(--border);
  color: var(--text);
  opacity: 0.6;
  cursor: default;
}
</style>
