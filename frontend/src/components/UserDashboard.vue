<script setup>
import { ref, onMounted, inject } from 'vue'
import { api, fmtDate } from '../api.js'
import TrekCard from './TrekCard.vue'
import StatusBadge from './StatusBadge.vue'
import Alerts from './Alerts.vue'

const nav = inject('nav')
const treks = ref([])
const bookings = ref([])
const error = ref('')
const message = ref('')

async function load() {
  try {
    treks.value = (await api('/treks')).treks.slice(0, 3)
    bookings.value = (await api('/my/bookings')).bookings
  } catch (e) {
    error.value = e.message
  }
}

function isBooked(trek) {
  return bookings.value.some((b) => b.trek_id === trek.id)
}

async function book(trek) {
  error.value = ''
  message.value = ''
  try {
    const data = await api('/treks/' + trek.id + '/book', 'POST')
    message.value = data.message
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h4 class="mb-3">Welcome, {{ nav.user.name }}!</h4>
    <Alerts />
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div class="d-flex justify-content-between align-items-center mb-2">
      <h6 class="mb-0">Available Treks</h6>
      <a href="#" @click.prevent="nav.go('browse')">Browse all →</a>
    </div>
    <div class="row g-3 mb-4">
      <div v-for="t in treks" :key="t.id" class="col-md-4">
        <TrekCard :trek="t" :booked="isBooked(t)" @book="book" @details="nav.go('browse')" />
      </div>
      <div v-if="!treks.length" class="col-12 text-muted">No treks are open right now.</div>
    </div>

    <div class="panel">
      <h6 class="mb-3">My Bookings</h6>
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Trek Name</th><th>Booking Date</th><th>Trek Dates</th><th>Status</th><th>Trek Status</th></tr></thead>
          <tbody>
            <tr v-for="b in bookings.slice(0, 5)" :key="b.id">
              <td>{{ b.trek_name }}</td><td>{{ fmtDate(b.booking_date) }}</td>
              <td class="small">{{ fmtDate(b.start_date) }} - {{ fmtDate(b.end_date) }}</td>
              <td><StatusBadge :text="b.status" /></td><td><StatusBadge :text="b.trek_status" /></td>
            </tr>
            <tr v-if="!bookings.length"><td colspan="5" class="text-center text-muted">You have no active bookings</td></tr>
          </tbody>
        </table>
      </div>
      <div class="text-end mt-3"><a href="#" @click.prevent="nav.go('bookings')">View All Bookings →</a></div>
    </div>
  </div>
</template>
