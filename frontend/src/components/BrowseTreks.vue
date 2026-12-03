<script setup>
import { ref, computed, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import TrekCard from './TrekCard.vue'
import StatusBadge from './StatusBadge.vue'

const treks = ref([])
const locations = ref([])
const bookedIds = ref([])
const q = ref('')
const difficulty = ref('')
const location = ref('')
const duration = ref('')
const error = ref('')
const message = ref('')
const selected = ref(null)
const page = ref(1)
const pageSize = 6

const totalPages = computed(() => Math.max(1, Math.ceil(treks.value.length / pageSize)))
const pagedTreks = computed(() => treks.value.slice((page.value - 1) * pageSize, page.value * pageSize))

async function load() {
  try {
    const params = new URLSearchParams({ q: q.value, difficulty: difficulty.value, location: location.value, duration: duration.value })
    const data = await api('/treks?' + params.toString())
    treks.value = data.treks
    locations.value = data.locations
    bookedIds.value = (await api('/my/bookings')).bookings.map((b) => b.trek_id)
    page.value = 1
  } catch (e) {
    error.value = e.message
  }
}

async function book(trek) {
  error.value = ''
  message.value = ''
  try {
    const data = await api('/treks/' + trek.id + '/book', 'POST')
    message.value = data.message
    selected.value = null
    await load()
  } catch (e) {
    error.value = e.message
    selected.value = null
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h4 class="mb-3">Browse Treks</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div class="row g-2 mb-4">
      <div class="col-md-4"><input v-model="q" class="form-control" placeholder="Search treks..." @input="load" /></div>
      <div class="col-md-2">
        <select v-model="difficulty" class="form-select" @change="load"><option value="">Difficulty: All</option><option>Easy</option><option>Moderate</option><option>Hard</option></select>
      </div>
      <div class="col-md-3">
        <select v-model="location" class="form-select" @change="load"><option value="">Location: All</option><option v-for="l in locations" :key="l">{{ l }}</option></select>
      </div>
      <div class="col-md-3">
        <select v-model="duration" class="form-select" @change="load">
          <option value="">Duration: All</option><option value="1-3">1 - 3 days</option><option value="4-7">4 - 7 days</option><option value="8-999">8+ days</option>
        </select>
      </div>
    </div>

    <div class="row g-3">
      <div v-for="t in pagedTreks" :key="t.id" class="col-md-6 col-xl-4">
        <TrekCard :trek="t" :booked="bookedIds.includes(t.id)" @book="book" @details="selected = $event" />
      </div>
      <div v-if="!treks.length" class="col-12 text-muted">No treks match your search.</div>
    </div>

    <div class="d-flex justify-content-center gap-1 mt-4">
      <button class="btn btn-sm btn-outline-secondary" :disabled="page === 1" @click="page--">‹</button>
      <button v-for="n in totalPages" :key="n" class="btn btn-sm" :class="n === page ? 'btn-primary' : 'btn-outline-secondary'" @click="page = n">{{ n }}</button>
      <button class="btn btn-sm btn-outline-secondary" :disabled="page === totalPages" @click="page++">›</button>
    </div>

    <div v-if="selected" class="popup-back" @click.self="selected = null">
      <div class="popup">
        <div class="trek-img rounded mb-3">⛰️</div>
        <h5>{{ selected.name }} <StatusBadge :text="selected.status" /></h5>
        <table class="table table-sm">
          <tbody>
            <tr><td class="text-muted">Location</td><td>{{ selected.location }}</td></tr>
            <tr><td class="text-muted">Difficulty</td><td>{{ selected.difficulty }}</td></tr>
            <tr><td class="text-muted">Duration</td><td>{{ selected.duration }} days</td></tr>
            <tr><td class="text-muted">Dates</td><td>{{ fmtDate(selected.start_date) }} - {{ fmtDate(selected.end_date) }}</td></tr>
            <tr><td class="text-muted">Slots Left</td><td>{{ selected.available_slots }}</td></tr>
            <tr><td class="text-muted">Trek Staff</td><td>{{ selected.staff_name || '-' }}</td></tr>
          </tbody>
        </table>
        <p class="small text-muted">{{ selected.description }}</p>
        <div class="d-flex gap-2">
          <button v-if="bookedIds.includes(selected.id)" class="btn btn-success" disabled>Booked ✓</button>
          <button v-else-if="selected.status === 'Open' && selected.available_slots > 0" class="btn btn-primary" @click="book(selected)">Book Now</button>
          <button v-else class="btn btn-secondary" disabled>Not Available</button>
          <button class="btn btn-outline-secondary" @click="selected = null">Close</button>
        </div>
      </div>
    </div>
  </div>
</template>
