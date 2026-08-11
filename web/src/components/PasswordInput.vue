<script setup>
defineProps({
  modelValue: {
    type: String,
    default: '',
  },
})
defineEmits(['update:modelValue'])
</script>

<template>
  <label class="field">
    <span class="field__label">Password</span>
    <input
      type="password"
      autocomplete="current-password"
      required
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
    />
  </label>
</template>

<style scoped>
.field {
  display: block;
  margin-bottom: 16px;
}

.field__label {
  display: block;
  margin-bottom: 4px;
  font-size: 14px;
}

input {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 16px;
  color: inherit;
  background: transparent;
}
</style>
