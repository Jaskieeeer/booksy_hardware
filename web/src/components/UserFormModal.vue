<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api/client'
import { useToast } from '../stores/toast'

const emit = defineEmits(['close', 'created'])

const toast = useToast()
const submitting = ref(false)
// Shown inline on the form, not a generic toast — the backend's detail
// distinguishes wrong domain vs. duplicate email vs. something else
// (Deviation 5's @booksy.com check lives server-side), and the admin needs
// that distinction to know what to fix rather than just "it failed."
const errorMessage = ref('')

const form = reactive({
  email: '',
  password: '',
  is_admin: false,
})

async function handleSubmit() {
  errorMessage.value = ''
  submitting.value = true
  try {
    const created = await api.post('/api/users', {
      email: form.email,
      password: form.password,
      is_admin: form.is_admin,
    })
    toast.show(`Added "${created.email}"`, 'success')
    emit('created', created)
    emit('close')
  } catch (err) {
    errorMessage.value = err.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="modal-backdrop" @click.self="$emit('close')">
    <div class="modal">
      <h2 class="modal__heading">Add User</h2>
      <form @submit.prevent="handleSubmit">
        <label class="field">
          <span class="field__label">Email</span>
          <input v-model="form.email" type="email" required />
        </label>
        <label class="field">
          <span class="field__label">Password</span>
          <input v-model="form.password" type="password" required />
        </label>
        <label class="field field--checkbox">
          <input v-model="form.is_admin" type="checkbox" />
          <span>Admin</span>
        </label>

        <p v-if="errorMessage" class="modal__error">{{ errorMessage }}</p>

        <div class="modal__actions">
          <button type="button" class="modal__cancel" @click="$emit('close')">Cancel</button>
          <button type="submit" class="modal__submit" :disabled="submitting">
            {{ submitting ? 'Adding…' : 'Add User' }}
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

.field--checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
}

.field--checkbox input {
  width: auto;
}

.field__label {
  display: block;
  margin-bottom: 4px;
  font-size: 14px;
}

.field input[type='email'],
.field input[type='password'] {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 14px;
  color: inherit;
  background: transparent;
}

.modal__error {
  margin: 0 0 14px;
  font-size: 13px;
  color: var(--error);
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
