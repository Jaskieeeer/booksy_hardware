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

async function handleReturn() {
  submitting.value = true
  try {
    const updated = await api.post(`/api/hardware/${props.device.id}/return`)
    inventory.patchItem(props.device.id, updated)
    toast.show(`Returned "${updated.name}"`, 'success')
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
    class="return-button"
    :disabled="device.status !== 'In Use' || submitting"
    @click="handleReturn"
  >
    {{ submitting ? 'Returning…' : 'Return' }}
  </button>
</template>

<style scoped>
.return-button {
  padding: 4px 12px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--accent);
  color: #fff;
  font-size: 13px;
  cursor: pointer;
}

.return-button:disabled {
  background: var(--border);
  color: var(--text);
  opacity: 0.6;
  cursor: default;
}
</style>
