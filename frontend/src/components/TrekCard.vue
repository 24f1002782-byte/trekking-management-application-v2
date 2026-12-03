<script setup>
defineProps({ trek: Object, booked: Boolean })
const emit = defineEmits(['book', 'details'])
</script>

<template>
  <div class="card h-100 trek-card">
    <div class="trek-img">⛰️</div>
    <div class="card-body">
      <h6 class="fw-bold">{{ trek.name }}</h6>
      <div class="small text-muted">📍 {{ trek.location }}</div>
      <div class="small">{{ trek.difficulty }}</div>
      <div class="small">{{ trek.duration }} Days</div>
      <div class="small mb-3">Slots Left: {{ trek.available_slots }}</div>
      <div class="d-flex gap-2">
        <button v-if="booked" class="btn btn-success btn-sm flex-fill" disabled>Booked ✓</button>
        <button v-else-if="trek.status === 'Open' && trek.available_slots > 0" class="btn btn-outline-primary btn-sm flex-fill" @click="emit('book', trek)">Book Now</button>
        <button v-else class="btn btn-outline-secondary btn-sm flex-fill" disabled>Not Available</button>
        <button class="btn btn-light border btn-sm" @click="emit('details', trek)">View Details</button>
      </div>
    </div>
  </div>
</template>
