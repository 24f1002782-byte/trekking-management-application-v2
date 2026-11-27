<script setup>
import { computed } from 'vue'

const props = defineProps({ text: String })
const colors = {
  Open: 'success', Approved: 'info', Pending: 'warning', Closed: 'secondary', Completed: 'primary',
  Booked: 'success', Cancelled: 'danger', Active: 'success', Blacklisted: 'danger',
  Started: 'warning', Ongoing: 'warning', 'Not Started': 'secondary'
}
const color = computed(() => colors[props.text] || 'secondary')
</script>

<template>
  <span class="badge" :class="'text-bg-' + color">{{ text }}</span>
</template>
