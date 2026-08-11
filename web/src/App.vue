<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Sidebar from './components/Sidebar.vue'
import Toast from './components/Toast.vue'

const route = useRoute()
// No nav on the login screen — every other route is authenticated (see
// router/authGuard.js) and gets the persistent Sidebar.
const showSidebar = computed(() => route.name !== 'login')
</script>

<template>
  <div v-if="showSidebar" class="app-shell">
    <Sidebar />
    <main class="app-shell__content">
      <router-view />
    </main>
  </div>
  <router-view v-else />

  <Toast />
</template>

<style scoped>
.app-shell {
  display: flex;
}

.app-shell__content {
  flex-grow: 1;
  min-width: 0;
  padding: 24px;
}
</style>
