<script setup>
import { computed, onMounted, ref } from 'vue'
import { useInventory } from '../stores/inventory'
import DataTable from '../components/DataTable.vue'
import StatusBadge from '../components/StatusBadge.vue'
import RentButton from '../components/RentButton.vue'
import AiSearchBar from '../components/AiSearchBar.vue'

const inventory = useInventory()

const columns = [
  { key: 'name', label: 'Device Name', sortable: true },
  { key: 'brand', label: 'Brand', sortable: true },
  { key: 'purchase_date', label: 'Purchase Date', sortable: true },
  { key: 'status', label: 'Status', sortable: true },
]

// null = no active search, show everything; otherwise the id list from the
// most recent POST /api/search response.
const searchIds = ref(null)

const visibleRows = computed(() => {
  if (searchIds.value === null) return inventory.items
  return inventory.items.filter((item) => searchIds.value.includes(item.id))
})

function handleSearchResults(ids) {
  searchIds.value = ids
}

onMounted(() => {
  inventory.fetch()
})
</script>

<template>
  <h1>Dashboard</h1>

  <AiSearchBar @results="handleSearchResults" />

  <DataTable :columns="columns" :rows="visibleRows" empty-message="No hardware found.">
    <template #cell-status="{ value }">
      <StatusBadge :status="value" />
    </template>
    <template #row-actions="{ row }">
      <RentButton :device="row" />
    </template>
  </DataTable>
</template>
