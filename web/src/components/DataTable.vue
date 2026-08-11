<script setup>
import { computed, ref, useSlots } from 'vue'

const props = defineProps({
  // [{ key, label, sortable }]
  columns: {
    type: Array,
    required: true,
  },
  rows: {
    type: Array,
    required: true,
  },
  rowKey: {
    type: String,
    default: 'id',
  },
  emptyMessage: {
    type: String,
    default: 'No records found.',
  },
})

const slots = useSlots()
const hasRowActions = computed(() => !!slots['row-actions'])
const columnCount = computed(() => props.columns.length + (hasRowActions.value ? 1 : 0))

// Lets a caller override how one column's cells render (e.g. a status pill
// instead of raw text) via a `#cell-<key>` scoped slot, without DataTable
// needing to know anything about that column's semantics.
function cellSlotName(column) {
  return `cell-${column.key}`
}
function hasCellSlot(column) {
  return !!slots[cellSlotName(column)]
}

const sortKey = ref(null)
const sortOrder = ref('asc')

function toggleSort(column) {
  if (!column.sortable) return

  if (sortKey.value === column.key) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = column.key
    sortOrder.value = 'asc'
  }
}

const sortedRows = computed(() => {
  if (!sortKey.value) return props.rows

  const key = sortKey.value
  const dir = sortOrder.value === 'asc' ? 1 : -1

  return [...props.rows].sort((a, b) => {
    const av = a[key]
    const bv = b[key]
    if (av == null && bv == null) return 0
    if (av == null) return -dir
    if (bv == null) return dir
    if (typeof av === 'number' && typeof bv === 'number') return (av - bv) * dir
    return String(av).localeCompare(String(bv)) * dir
  })
})
</script>

<template>
  <table class="data-table">
    <thead>
      <tr>
        <th
          v-for="column in columns"
          :key="column.key"
          :class="{ 'data-table__th--sortable': column.sortable }"
          @click="toggleSort(column)"
        >
          {{ column.label }}
          <span v-if="column.sortable" class="data-table__sort-indicator">
            <template v-if="sortKey === column.key">{{ sortOrder === 'asc' ? '▲' : '▼' }}</template>
            <template v-else>⇅</template>
          </span>
        </th>
        <th v-if="hasRowActions" class="data-table__th--actions">Actions</th>
      </tr>
    </thead>
    <tbody>
      <tr v-if="sortedRows.length === 0">
        <td :colspan="columnCount" class="data-table__empty">
          <slot name="empty-state">{{ emptyMessage }}</slot>
        </td>
      </tr>
      <tr v-for="row in sortedRows" :key="row[rowKey]">
        <td v-for="column in columns" :key="column.key">
          <slot
            v-if="hasCellSlot(column)"
            :name="cellSlotName(column)"
            :row="row"
            :value="row[column.key]"
          />
          <template v-else>{{ row[column.key] }}</template>
        </td>
        <td v-if="hasRowActions" class="data-table__actions">
          <slot name="row-actions" :row="row" />
        </td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid var(--border);
}

.data-table th {
  font-weight: 600;
  user-select: none;
}

.data-table__th--sortable {
  cursor: pointer;
}

.data-table__sort-indicator {
  display: inline-block;
  margin-left: 4px;
  opacity: 0.6;
  font-size: 11px;
}

.data-table__th--actions {
  text-align: right;
}

.data-table__actions {
  text-align: right;
  white-space: nowrap;
}

.data-table__empty {
  text-align: center;
  padding: 32px 12px;
  opacity: 0.7;
}
</style>
