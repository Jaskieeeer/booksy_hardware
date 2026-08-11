<script setup>
defineProps({
  title: {
    type: String,
    default: 'Booksy Hardware Hub',
  },
})
</script>

<template>
  <div class="login-card">
    <h1 class="login-card__heading">{{ title }}</h1>
    <slot />
  </div>
</template>

<style scoped>
.login-card {
  width: min(360px, 100%);
  margin: 0 auto;
  padding: 32px;
  border: 1px solid var(--border);
  border-radius: 8px;
}

.login-card__heading {
  font-size: 22px;
  margin: 0 0 24px;
  text-align: center;
}
</style>
