<script setup>
import { ref } from 'vue'
import { api } from '../api/client'
import { useToast } from '../stores/toast'

// Emits the matching ids from POST /api/search, or null to mean "no active
// search — show everything." Filtering the already-fetched list against
// those ids is the caller's job (DashboardView), not this component's.
const emit = defineEmits(['results'])

const query = ref('')
const searching = ref(false)

async function handleSubmit() {
  const trimmed = query.value.trim()
  if (!trimmed) {
    emit('results', null)
    return
  }

  searching.value = true
  try {
    const { ids } = await api.post('/api/search', { query: trimmed })
    emit('results', ids)
  } catch (err) {
    useToast().show(err.message, 'error')
  } finally {
    searching.value = false
  }
}

function handleClear() {
  query.value = ''
  emit('results', null)
}
</script>

<template>
  <form class="ai-search-bar" @submit.prevent="handleSubmit">
    <input
      v-model="query"
      type="text"
      class="ai-search-bar__input"
      placeholder="Ask AI... e.g. something to test a mobile app on"
    />
    <button type="submit" class="ai-search-bar__button" :disabled="searching">
      {{ searching ? 'Searching…' : 'Search' }}
    </button>
    <button
      v-if="query"
      type="button"
      class="ai-search-bar__button ai-search-bar__button--clear"
      @click="handleClear"
    >
      Clear
    </button>
  </form>
</template>

<style scoped>
.ai-search-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.ai-search-bar__input {
  flex-grow: 1;
  max-width: 480px;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 14px;
  color: inherit;
  background: transparent;
}

.ai-search-bar__button {
  padding: 8px 14px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--accent);
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}

.ai-search-bar__button:disabled {
  opacity: 0.6;
  cursor: default;
}

.ai-search-bar__button--clear {
  background: transparent;
  color: inherit;
}
</style>
