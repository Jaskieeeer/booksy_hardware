<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import { useInventory } from '../stores/inventory'
import { useToast } from '../stores/toast'
import DataTable from '../components/DataTable.vue'
import StatusBadge from '../components/StatusBadge.vue'
import RepairToggle from '../components/RepairToggle.vue'
import DeleteButton from '../components/DeleteButton.vue'
import AddDeviceModal from '../components/AddDeviceModal.vue'
import UserFormModal from '../components/UserFormModal.vue'

const inventory = useInventory()
const activeTab = ref('hardware')
const showAddModal = ref(false)

const columns = [
  { key: 'name', label: 'Device Name', sortable: true },
  { key: 'brand', label: 'Brand', sortable: true },
  { key: 'purchase_date', label: 'Purchase Date', sortable: true },
  { key: 'status', label: 'Status', sortable: true },
]

const users = ref([])
const showAddUserModal = ref(false)

const userColumns = [
  { key: 'email', label: 'Email', sortable: true },
  { key: 'is_admin', label: 'Admin', sortable: true },
]

async function fetchUsers() {
  try {
    users.value = await api.get('/api/users')
  } catch (err) {
    useToast().show(err.message, 'error')
  }
}

function handleUserCreated(user) {
  users.value.push(user)
}

onMounted(() => {
  // Same store Dashboard/My Rentals populate — only fetch if nothing has
  // loaded it yet (e.g. a direct reload on /admin).
  if (inventory.items.length === 0) {
    inventory.fetch()
  }
  // Small list, no lazy-loading complexity needed — just fetch on mount
  // rather than gating it behind tab activation.
  fetchUsers()
})
</script>

<template>
  <h1>Admin</h1>

  <div class="admin-tabs">
    <button
      type="button"
      class="admin-tabs__tab"
      :class="{ 'admin-tabs__tab--active': activeTab === 'hardware' }"
      @click="activeTab = 'hardware'"
    >
      Hardware
    </button>
    <button
      type="button"
      class="admin-tabs__tab"
      :class="{ 'admin-tabs__tab--active': activeTab === 'users' }"
      @click="activeTab = 'users'"
    >
      Users
    </button>
  </div>

  <section v-if="activeTab === 'hardware'">
    <div class="admin-hardware__toolbar">
      <button type="button" class="admin-hardware__add" @click="showAddModal = true">
        + Add Device
      </button>
    </div>

    <DataTable :columns="columns" :rows="inventory.items" empty-message="No hardware found.">
      <template #cell-status="{ value }">
        <StatusBadge :status="value" />
      </template>
      <template #row-actions="{ row }">
        <div class="admin-hardware__actions">
          <RepairToggle :device="row" />
          <DeleteButton :device="row" />
        </div>
      </template>
    </DataTable>

    <AddDeviceModal v-if="showAddModal" @close="showAddModal = false" />
  </section>

  <section v-else>
    <div class="admin-hardware__toolbar">
      <button type="button" class="admin-hardware__add" @click="showAddUserModal = true">
        + Add User
      </button>
    </div>

    <DataTable :columns="userColumns" :rows="users" empty-message="No accounts found.">
      <template #cell-is_admin="{ value }">{{ value ? 'Yes' : 'No' }}</template>
    </DataTable>

    <UserFormModal
      v-if="showAddUserModal"
      @close="showAddUserModal = false"
      @created="handleUserCreated"
    />
  </section>
</template>

<style scoped>
.admin-tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 16px;
}

.admin-tabs__tab {
  padding: 8px 16px;
  border: none;
  background: transparent;
  color: inherit;
  font-size: 14px;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
}

.admin-tabs__tab--active {
  border-bottom-color: var(--accent);
  font-weight: 600;
}

.admin-hardware__toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 12px;
}

.admin-hardware__add {
  padding: 8px 14px;
  border: none;
  border-radius: 4px;
  background: var(--accent);
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}

.admin-hardware__actions {
  display: flex;
  align-items: center;
  gap: 12px;
  justify-content: flex-end;
}
</style>
