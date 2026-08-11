<script setup>
import { useToast } from '../stores/toast'

const toast = useToast()
</script>

<template>
  <div class="toast-stack">
    <div
      v-for="message in toast.messages"
      :key="message.id"
      class="toast"
      :class="`toast--${message.type}`"
    >
      {{ message.text }}
    </div>
  </div>
</template>

<style scoped>
.toast-stack {
  position: fixed;
  top: 16px;
  right: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 1000;
}

.toast {
  padding: 10px 16px;
  border-radius: 6px;
  font-size: 14px;
  color: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.toast--success {
  background: #1a7f37;
}

.toast--error {
  background: var(--error);
}
</style>
