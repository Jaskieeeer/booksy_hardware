<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api/client'
import { useInventory } from '../stores/inventory'
import { useToast } from '../stores/toast'

const emit = defineEmits(['close'])

const inventory = useInventory()
const toast = useToast()
const submitting = ref(false)

// Name, Brand, Purchase Date only — no Serial Number/Category. Deviation 1:
// the seed has neither field, so Add Device doesn't invent data for them.
const form = reactive({
  name: '',
  brand: '',
  purchase_date: '',
})

async function handleSubmit() {
  submitting.value = true
  try {
    const created = await api.post('/api/hardware', {
      name: form.name,
      brand: form.brand,
      purchase_date: form.purchase_date || null,
    })
    inventory.addItem(created)
    toast.show(`Added "${created.name}"`, 'success')
    emit('close')
  } catch (err) {
    toast.show(err.message, 'error')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="modal-backdrop" @click.self="$emit('close')">
    <div class="modal">
      <h2 class="modal__heading">Add New Device</h2>
      <form @submit.prevent="handleSubmit">
        <label class="field">
          <span class="field__label">Name</span>
          <input v-model="form.name" type="text" required />
        </label>
        <label class="field">
          <span class="field__label">Brand</span>
          <input v-model="form.brand" type="text" required />
        </label>
        <label class="field">
          <span class="field__label">Purchase Date</span>
          <input v-model="form.purchase_date" type="date" />
        </label>

        <div class="modal__actions">
          <button type="button" class="modal__cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="modal__submit" :disabled="submitting">
            {{ submitting ? 'Adding…' : 'Add Device' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 900;
}

.modal {
  width: min(360px, 90vw);
  padding: 24px;
  border-radius: 8px;
  background: var(--bg);
  border: 1px solid var(--border);
}

.modal__heading {
  margin: 0 0 16px;
  font-size: 20px;
}

.field {
  display: block;
  margin-bottom: 14px;
}

.field__label {
  display: block;
  margin-bottom: 4px;
  font-size: 14px;
}

.field input {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 14px;
  color: inherit;
  background: transparent;
}

.modal__actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}

.modal__cancel,
.modal__submit {
  padding: 8px 14px;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
}

.modal__cancel {
  border: 1px solid var(--border);
  background: transparent;
  color: inherit;
}

.modal__submit {
  border: none;
  background: var(--accent);
  color: #fff;
}

.modal__submit:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
