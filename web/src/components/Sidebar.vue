<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

function handleLogout() {
  // No backend call: JWT is stateless and /api/auth/logout doesn't exist
  // (removed — see the docs audit). Logging out just discards the local
  // token and sends the user back to /login.
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <nav class="sidebar">
    <ul class="sidebar__nav">
      <li>
        <RouterLink to="/dashboard" class="sidebar__link">Hardware List</RouterLink>
      </li>
      <li>
        <RouterLink to="/my-rentals" class="sidebar__link">My Rentals</RouterLink>
      </li>
      <li v-if="auth.user?.is_admin">
        <RouterLink to="/admin" class="sidebar__link">Admin Panel</RouterLink>
      </li>
    </ul>

    <div class="sidebar__footer">
      <p class="sidebar__email">{{ auth.user?.email }}</p>
      <button type="button" class="sidebar__logout" @click="handleLogout">Logout</button>
    </div>
  </nav>
</template>

<style scoped>
.sidebar {
  width: 220px;
  height: 100%;
  min-height: 100vh;
  box-sizing: border-box;
  padding: 20px 12px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--border);
}

.sidebar__nav {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex-grow: 1;
}

.sidebar__link {
  display: block;
  padding: 8px 10px;
  border-radius: 6px;
  color: inherit;
  text-decoration: none;
  font-size: 14px;
}

.sidebar__link:hover {
  background: var(--border);
}

.sidebar__link.router-link-active {
  background: var(--accent);
  color: #fff;
}

.sidebar__footer {
  border-top: 1px solid var(--border);
  padding-top: 12px;
}

.sidebar__email {
  margin: 0 0 8px;
  font-size: 13px;
  opacity: 0.75;
  overflow-wrap: anywhere;
}

.sidebar__logout {
  width: 100%;
  padding: 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: transparent;
  color: inherit;
  font-size: 14px;
  cursor: pointer;
}

.sidebar__logout:hover {
  background: var(--border);
}
</style>
