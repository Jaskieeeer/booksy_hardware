<script setup>
import { computed, onMounted } from 'vue'
import { useInventory } from '../stores/inventory'
import { useAuthStore } from '../stores/auth'
import DataTable from '../components/DataTable.vue'
import StatusBadge from '../components/StatusBadge.vue'
import ReturnButton from '../components/ReturnButton.vue'

const inventory = useInventory()
const auth = useAuthStore()

const columns = [
  { key: 'name', label: 'Device Name', sortable: true },
  { key: 'brand', label: 'Brand', sortable: true },
  { key: 'purchase_date', label: 'Purchase Date', sortable: true },
  { key: 'status', label: 'Status', sortable: true },
]

// assigned_to is the renter's email (a string, not a user id) — see
// app/models.py's Hardware.assigned_to and CLAUDE.md.
const myRentals = computed(() =>
  inventory.items.filter((item) => item.assigned_to === auth.user?.email)
)

onMounted(() => {
  // Reuse Dashboard's already-fetched list when it exists; only fetch here
  // if this view was reached directly (e.g. a reload on this route) without
  // Dashboard having populated the store first.
  if (inventory.items.length === 0) {
    inventory.fetch()
  }
})
</script>

<template>
  <h1>My Rentals</h1>

  <DataTable
    :columns="columns"
    :rows="myRentals"
    empty-message="You don't have any active rentals"
  >
    <template #cell-status="{ value }">
      <StatusBadge :status="value" />
    </template>
    <template #row-actions="{ row }">
      <ReturnButton :device="row" />
    </template>
  </DataTable>
</template>
