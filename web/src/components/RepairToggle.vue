<script setup>
import { computed, ref } from 'vue'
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

const isInRepair = computed(() => props.device.status === 'Repair')

async function handleToggle() {
  // Guards a double-click/rapid-refire the same way the disabled attribute
  // does, but synchronously — Vue doesn't repaint `:disabled` until the
  // next tick, so two clicks in the same tick would otherwise both pass.
  if (submitting.value) return
  submitting.value = true

  // Target is read from the device's current status at click time, never
  // toggled blindly from the switch's own visual state — CLAUDE.md requires
  // /repair to be idempotent under a double-click or two concurrent admins,
  // so a stale/cached target could send the wrong explicit transition.
  const target = props.device.status === 'Repair' ? 'Available' : 'Repair'

  try {
    const updated = await api.post(`/api/hardware/${props.device.id}/repair`, { to: target })
    inventory.patchItem(props.device.id, updated)
    toast.show(`Marked "${updated.name}" as ${updated.status}`, 'success')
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
    class="repair-toggle"
    :class="{ 'repair-toggle--active': isInRepair }"
    role="switch"
    :aria-checked="isInRepair"
    :disabled="submitting"
    @click="handleToggle"
  >
    <span class="repair-toggle__track">
      <span class="repair-toggle__thumb" />
    </span>
    <span class="repair-toggle__label">{{ isInRepair ? 'In Repair' : 'Mark Repair' }}</span>
  </button>
</template>

<style scoped>
.repair-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: none;
  background: transparent;
  color: inherit;
  font-size: 13px;
  cursor: pointer;
  padding: 0;
}

.repair-toggle:disabled {
  opacity: 0.6;
  cursor: default;
}

.repair-toggle__track {
  display: inline-block;
  width: 32px;
  height: 18px;
  border-radius: 999px;
  background: var(--border);
  position: relative;
  transition: background 0.15s;
  flex-shrink: 0;
}

.repair-toggle--active .repair-toggle__track {
  background: #cf222e;
}

.repair-toggle__thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.15s;
}

.repair-toggle--active .repair-toggle__thumb {
  transform: translateX(14px);
}

.repair-toggle__label {
  white-space: nowrap;
}
</style>
