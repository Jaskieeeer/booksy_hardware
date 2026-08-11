<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: {
    type: String,
    required: true,
  },
})

// Only Available/In Use/Repair are modeled states (CLAUDE.md's Rental
// Engine); anything else (e.g. the seed's "Unknown") falls back to a
// neutral color rather than misleadingly borrowing one of these three.
const STYLES = {
  Available: { fg: '#1a7f37', bg: 'rgba(26, 127, 55, 0.14)' },
  'In Use': { fg: '#9a6700', bg: 'rgba(154, 103, 0, 0.14)' },
  Repair: { fg: '#cf222e', bg: 'rgba(207, 34, 46, 0.14)' },
}
const DEFAULT_STYLE = { fg: '#57606a', bg: 'rgba(87, 96, 106, 0.14)' }

const style = computed(() => STYLES[props.status] || DEFAULT_STYLE)
</script>

<template>
  <span class="status-badge" :style="{ color: style.fg, backgroundColor: style.bg }">
    {{ status }}
  </span>
</template>

<style scoped>
.status-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.8;
  white-space: nowrap;
}
</style>
